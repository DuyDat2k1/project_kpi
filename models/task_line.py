from odoo import models, fields, api
from odoo.exceptions import AccessError, ValidationError
from datetime import datetime
from dateutil.relativedelta import relativedelta

class TaskLine(models.Model):
    _name = "kpi.task.line"
    _description = "Dòng công việc trong dự án với KPI tháng"
    task_id = fields.Many2one("project.task", string="Công việc", required=True)
    name = fields.Char(string="Tên dòng công việc", required=True)
    task_assigner = fields.Many2one('res.users',string='Người giao nhiệm vụ',required=True,tracking=True)
    task_performer = fields.Many2one('hr.employee',string='Người thực hiện',required=True,tracking=True)
    description = fields.Text(string="Mô tả")
    state = fields.Selection(selection=[('draft', 'Bắt đầu'),('in_progress', 'Đang thực hiện'),('done', 'Hoàn thành'),('cancel', 'Hủy'),],string='Trạng thái',default='draft',tracking=True)
    @api.model
    def create(self, vals):
        record = super().create(vals)
        group = self.env.ref('project_kpi.group_task_performer')
        if record.task_performer and record.task_performer.user_id:
            record.task_performer.user_id.write({'groups_id': [(4, group.id)]})

        return record
    @api.constrains('task_id')
    def _check_task_assigner(self):
        for rec in self:
            if self.env.user not in rec.task_id.user_ids:
                raise AccessError("Bạn không được giao task này nên không thể tạo bản ghi.")
    def get_attendance_for_task(self, month=None, year=None):
        """
        Trả về recordset hr.attendance của nhân viên thực hiện task
        trong tháng và năm cho trước. Nếu không có tháng/năm, lấy tháng hiện tại.
        """
        self.ensure_one()  # Chỉ lấy cho 1 task

        if not self.task_performer:
            return self.env['hr.attendance']
        today = datetime.today()
        month = month or today.month
        year = year or today.year

        # Tính ngày đầu và cuối tháng
        start_date = datetime(year, month, 1)
        end_date = start_date + relativedelta(months=1, days=-1)

        # Lấy hr.attendance cho nhân viên này trong khoảng tháng
        Attendance = self.env['hr.attendance']
        records = Attendance.search([
            ('employee_id', '=', self.task_performer.id),
            ('check_in', '>=', start_date),
            ('check_in', '<=', end_date),
        ])

        return records
    def action_start_task(self):
        self.state = 'in_progress'

   