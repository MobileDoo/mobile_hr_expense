from odoo import _, api, models


class MobileApi(models.AbstractModel):
    _inherit = 'mobile.api'

    @api.model
    def _mobile_features(self):
        return super()._mobile_features() + ['expense']

    @api.model
    def _mobile_record_services(self):
        return dict(
            super()._mobile_record_services(),
            expense='mobile.expense.service',
            expense_report='mobile.expense.report.service',
        )

    @api.model
    def _mobile_access(self):
        access = super()._mobile_access()
        user = self.env.user
        Expense = self.env['hr.expense']
        if not Expense.check_access_rights('read', raise_exception=False):
            return access
        capabilities = {
            'submit': bool(user.employee_id) and Expense.check_access_rights('create', raise_exception=False),
            'approve': user.has_group('hr_expense.group_hr_expense_team_approver'),
            # Expenses are approved in reports (Odoo 19 approves expenses one by one).
            'reports': True,
        }
        if any(capabilities.values()):
            access['expense'] = capabilities
            if capabilities['approve']:
                access.setdefault('dashboard', {})['view'] = True  # the overview shows what they can manage
        return access

    @api.model
    def _mobile_home_tiles(self):
        return super()._mobile_home_tiles() + [
            {'key': 'expense', 'label': _('Expenses'), 'feature': 'expense', 'capability': 'submit', 'sequence': 20},
            {'key': 'expense_reports', 'label': _('Expense reports'), 'feature': 'expense', 'capability': 'submit', 'sequence': 21},
            {'key': 'expense_approve', 'label': _('Approve expenses'), 'feature': 'expense', 'capability': 'approve', 'sequence': 22},
        ]

    @api.model
    def _mobile_home_shortcuts(self):
        return super()._mobile_home_shortcuts() + [
            {'key': 'expense_new', 'label': _('New expense'), 'feature': 'expense', 'capability': 'submit'},
        ]

    @api.model
    def _mobile_home_tabs(self):
        return super()._mobile_home_tabs() + [
            {'key': 'expenses', 'label': _('Expenses'), 'feature': 'expense', 'capability': 'submit', 'sequence': 50},
        ]
