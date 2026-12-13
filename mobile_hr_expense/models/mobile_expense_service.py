"""Expenses on mobile (Odoo 19+): no expense reports anymore.

Odoo's flow is expense -> "Submit" -> the manager approves or refuses each
expense -> accounting posts it. Every button comes from the real form view;
posting and splitting stay on the web client.
"""
from odoo import _, api, models

# Accounting and splitting stay on the web client.
DESKTOP_ONLY_BUTTONS = {
    'object:action_post', 'object:action_split_wizard', 'object:action_open_split_expense',
    'object:action_open_account_move', 'object:action_show_same_receipt_expense_ids',
}


class MobileExpenseService(models.AbstractModel):
    _name = 'mobile.expense.service'
    _inherit = 'mobile.record.service'
    _description = 'Mobile Expense Service'

    _mobile_model = 'hr.expense'
    _mobile_feature = 'expense'
    _mobile_create_capability = 'submit'
    _mobile_scope_capabilities = {'mine': 'submit', 'to_approve': 'approve'}
    _mobile_approve_buttons = ('action_approve_expense_sheets', 'action_approve')
    _mobile_core_field_names = [
        'name',
        'product_id',
        'total_amount_currency',
        'price_unit',
        'quantity',
        'currency_id',
        'tax_ids',
        'date',
        'payment_mode',
        'employee_id',
        'manager_id',
        'description',
        'state',
    ]
    _mobile_list_field_names = [
        'name', 'product_id', 'date', 'total_amount_currency', 'currency_id', 'state', 'payment_mode', 'employee_id',
    ]

    @api.model
    def _mobile_new_context(self):
        employee = self.env.user.employee_id
        return {'default_employee_id': employee.id} if employee else {}

    @api.model
    def _mobile_domain(self, scope, params):
        if scope == 'mine':
            employee = self.env.user.employee_id
            return [('employee_id', '=', employee.id)] if employee else [('id', '=', 0)]
        if scope == 'to_approve':
            if self.env.user.has_group('hr_expense.group_hr_expense_user'):
                return [('state', '=', 'submitted')]
            return [('state', '=', 'submitted'), ('manager_id', '=', self.env.uid)]
        return super()._mobile_domain(scope, params)

    @api.model
    def _mobile_order(self, scope):
        return 'date desc, id desc'

    @api.model
    def _mobile_buttons(self, record, buttons):
        return [b for b in super()._mobile_buttons(record, buttons) if b['key'] not in DESKTOP_ONLY_BUTTONS]

    @api.model
    def _mobile_on_state_change(self, expense, old_state, new_state):
        """Tell the employee their expense was approved or refused (approvers get the activity push)."""
        user = expense.employee_id.user_id
        if not user or user == self.env.user or new_state not in ('approved', 'refused'):
            return
        expense = expense.with_context(lang=user.lang)
        title = _('Expense approved') if new_state == 'approved' else _('Expense refused')
        amount = f'{expense.total_amount_currency:,.2f} {expense.currency_id.name or ""}'.strip()
        self.env['mobile.push.message']._enqueue(user, title, f'{expense.name} · {amount}', {
            'type': 'expense', 'model': 'hr.expense', 'res_id': expense.id, 'state': new_state,
        })
