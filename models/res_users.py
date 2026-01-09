from odoo import models, api

class ResUsers(models.Model):
    _inherit = 'res.users'
    @api.model
    def create(self, vals):
        user = super().create(vals)
        if not user.employee_id:
            employee_vals = {
                'name': user.name,
                'user_id': user.id,
                'work_email': user.login or user.email,
                'company_id': user.company_id.id,
            }
            self.env['hr.employee'].create(employee_vals)

        return user
