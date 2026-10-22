from odoo import _, api, models


class MobileDashboardService(models.AbstractModel):
    _inherit = 'mobile.dashboard.service'

    @api.model
    def _card_defs(self):
        return super()._card_defs() + [
            {'key': 'expense_to_approve', 'section': 'approvals', 'feature': 'expense', 'capability': 'approve',
             'build': '_card_expense_to_approve'},
        ]

    @api.model
    def _card_expense_to_approve(self):
        # Odoo up to 18 approves expense reports, Odoo 19 and later the expenses one by one.
        for name in ('mobile.expense.report.service', 'mobile.expense.service'):
            if name in self.env and 'to_approve' in self.env[name]._mobile_scope_capabilities:
                service = self.env[name]
                return self._count_card(service._mobile_model, service._mobile_scope_domain('to_approve', {}),
                                        _('Expenses to approve'), 'receipt', 'amber',
                                        tile='expense_approve', tone_if_any='warn')
        return None
