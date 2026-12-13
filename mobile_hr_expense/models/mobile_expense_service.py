"""Expenses on mobile: expenses (employees) and expense reports (approvers).

Odoo's flow is expense -> "Create Report" -> report "Submit to Manager" ->
approve/refuse on the report. The mobile "Submit" button chains the first two
steps; every other action comes from the real form views.
"""
from odoo import _, api, models

SUBMIT_BUTTON = 'submit'


class MobileExpenseService(models.AbstractModel):
    _name = 'mobile.expense.service'
    _inherit = 'mobile.record.service'
    _description = 'Mobile Expense Service'

    _mobile_model = 'hr.expense'
    _mobile_feature = 'expense'
    _mobile_create_capability = 'submit'
    _mobile_scope_capabilities = {'mine': 'submit'}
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
        'description',
        'state',
        'sheet_id',
    ]
    _mobile_list_field_names = [
        'name', 'product_id', 'date', 'total_amount_currency', 'currency_id', 'state', 'sheet_id', 'payment_mode',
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
        return super()._mobile_domain(scope, params)

    @api.model
    def _mobile_order(self, scope):
        return 'date desc, id desc'

    @api.model
    def _mobile_buttons(self, record, buttons):
        """Replace "Create Report" by a one-tap "Submit" for the employee's own draft expenses."""
        buttons = super()._mobile_buttons(record, buttons)
        can_submit = record.state == 'draft' and not record.sheet_id and record.employee_id.user_id == self.env.user
        if not can_submit:
            return buttons
        submit = {
            'key': f'mobile:{SUBMIT_BUTTON}', 'type': 'mobile', 'name': SUBMIT_BUTTON,
            'label': _('Submit for approval'), 'style': 'primary', 'confirm': False,
        }
        return [submit] + [b for b in buttons if b['key'] != 'object:action_submit_expenses']

    @api.model
    def _mobile_run_button(self, record, name):
        if name != SUBMIT_BUTTON:
            return super()._mobile_run_button(record, name)
        record.action_submit_expenses()
        if record.sheet_id:
            if hasattr(record.sheet_id, 'detect_exceptions'):
                # OCA hr_expense_exception looks the report up on another connection: it must be committed first
                # (in Odoo's web client "Create Report" and "Submit" are two requests too).
                record.flush_recordset()
                self.env.cr.commit()
            record.sheet_id.action_submit_sheet()
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {'message': _('Expense submitted for approval.'), 'type': 'success'},
        }


class MobileExpenseReportService(models.AbstractModel):
    _name = 'mobile.expense.report.service'
    _inherit = 'mobile.record.service'
    _description = 'Mobile Expense Report Service'

    _mobile_model = 'hr.expense.sheet'
    _mobile_feature = 'expense'
    _mobile_create_capability = None  # reports are created from expenses
    _mobile_scope_capabilities = {'mine': 'submit', 'to_approve': 'approve'}
    _mobile_approve_buttons = ('action_approve_expense_sheets', 'action_approve')
    _mobile_core_field_names = [
        'name', 'employee_id', 'state', 'total_amount', 'currency_id', 'payment_mode', 'user_id',
        'approval_date', 'expense_line_ids',
    ]
    _mobile_list_field_names = ['name', 'employee_id', 'total_amount', 'currency_id', 'state', 'create_date']

    @api.model
    def _mobile_domain(self, scope, params):
        if scope == 'mine':
            employee = self.env.user.employee_id
            return [('employee_id', '=', employee.id)] if employee else [('id', '=', 0)]
        if scope == 'to_approve':
            if self.env.user.has_group('hr_expense.group_hr_expense_user'):
                return [('state', '=', 'submit')]
            return [('state', '=', 'submit'), ('user_id', '=', self.env.uid)]
        return super()._mobile_domain(scope, params)

    @api.model
    def _mobile_order(self, scope):
        return 'create_date desc, id desc'

    @api.model
    def _mobile_on_state_change(self, sheet, old_state, new_state):
        """Tell the employee their report was approved or refused (approvers get the activity push)."""
        user = sheet.employee_id.user_id
        if not user or user == self.env.user or new_state not in ('approve', 'cancel'):
            return
        sheet = sheet.with_context(lang=user.lang)
        title = _('Expense report approved') if new_state == 'approve' else _('Expense report refused')
        amount = f'{sheet.total_amount:,.2f} {sheet.currency_id.name or ""}'.strip()
        self.env['mobile.push.message']._enqueue(user, title, f'{sheet.name} · {amount}', {
            'type': 'expense', 'model': 'hr.expense.sheet', 'res_id': sheet.id, 'state': new_state,
        })
