from odoo import models


class HrExpenseSheet(models.Model):
    _inherit = 'hr.expense.sheet'

    def write(self, vals):
        before = {sheet.id: sheet.state for sheet in self}
        result = super().write(vals)
        service = self.env['mobile.expense.report.service']
        for sheet in self:
            if before.get(sheet.id) != sheet.state:
                service._mobile_on_state_change(sheet, before.get(sheet.id), sheet.state)
        return result
