from odoo import models


class HrExpense(models.Model):
    _inherit = 'hr.expense'

    def write(self, vals):
        before = {expense.id: expense.state for expense in self}
        result = super().write(vals)
        service = self.env['mobile.expense.service']
        for expense in self:
            if before.get(expense.id) != expense.state:
                service._mobile_on_state_change(expense, before.get(expense.id), expense.state)
        return result
