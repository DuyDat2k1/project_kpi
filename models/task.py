# -*- coding: utf-8 -*-
from odoo import api, fields, models
from odoo.exceptions import ValidationError

class ProjectTask(models.Model):
    _inherit = "project.task"
    kpi_month = fields.Selection( selection=[(str(i), f"Tháng {i}") for i in range(1, 13)],string="Tháng đánh giá",required=True)
    task_line_ids = fields.One2many(comodel_name="kpi.task.line",String="Dòng công việc KPI tháng",inverse_name="task_id")
    month_kpi_weight = fields.Float(string="Trọng só KPI tháng (%)")
    kpi_monthly_employee_ids = fields.One2many("kpi.monthly.employee", "task_id", string="KPI tháng theo nhân viên")
    sum_kpi_monthly_employee = fields.Float(compute='_compute_month_kpi', store=True, string="Tổng điểm KPI tháng", readonly=True)
    month_kpi_score = fields.Float(compute='_compute_month_kpi', store=True, string="Điểm KPI tháng", readonly=True)
    task_line_count = fields.Integer(string=' số lượng task line',compute='_compute_task_line_count')
  
    @api.model
    def create(self, vals):
        task = super().create(vals)
        group_assigner = self.env.ref('project_kpi.group_task_assigner')
        if task.user_ids:
            for user in task.user_ids:
                # Thêm user vào group assigner nếu chưa có
                if group_assigner not in user.groups_id:
                    user.write({'groups_id': [(4, group_assigner.id)]})
        return task
    @api.depends("kpi_monthly_employee_ids.kpi_score")
    def _compute_month_kpi(self):
        for task in self:
            lines = task.kpi_monthly_employee_ids
            if not lines:
                task.month_kpi_weight = 0
                task.month_kpi_score = 0
                task.sum_kpi_monthly_employee = 0
                continue

            task.sum_kpi_monthly_employee = sum(lines.mapped('kpi_score'))
            task.month_kpi_score = (task.sum_kpi_monthly_employee * task.month_kpi_weight) / 100
    def _compute_task_line_count(self):
        for task in self:
            task.task_line_count = len(task.task_line_ids)
    @api.onchange('date_deadline', 'kpi_month')
    def _onchange_deadline_kpi(self):
        if self.date_deadline:
            if self.date_deadline.month != int(self.kpi_month):
                return {
                    'warning': {
                        'title': 'Deadline không hợp lệ',
                        'message': 'Deadline phải nằm trong tháng KPI.'
                    }
                }
    @api.constrains('kpi_month', 'project_id')
    def _check_unique_kpi_month(self):
        for task in self:
            if not task.kpi_month or not task.project_id:
                continue

            domain = [
                ('id', '!=', task.id),
                ('project_id', '=', task.project_id.id),
                ('kpi_month', '=', task.kpi_month),
            ]

            count = self.search_count(domain)
            if count:
                raise ValidationError(
                    f"Tháng KPI {task.kpi_month} đã tồn tại trong project này."
                )
    def action_open_task_lines(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'KPI dòng công việc',
            'res_model': 'kpi.task.line',
            'view_mode': 'tree,form',
            'domain': [('task_id', '=', self.id)],
            'context': {
                'default_task_id': self.id,
                'group_by': 'task_id'
            }
        }
   