from odoo import api, fields, models 
from datetime import datetime
from dateutil.relativedelta import relativedelta

class KPIMonthlyEmployee(models.Model):
    _name = 'kpi.monthly.employee'
    _description = 'KPI tháng theo nhân viên'

    name = fields.Char(string='Tên KPI tháng', compute='_compute_name', store=True)
    task_id = fields.Many2one('project.task', string='Công việc', required=True)
    employee_id = fields.Many2one('hr.employee', string='Nhân viên', required=True,
                                  help="Nhân viên thực hiện task (lấy từ task_line.task_performer)")
    task_line_ids = fields.Many2many('kpi.task.line', string='Dòng công việc',
                                     compute='_compute_task_lines_for_employee', store=True)
    kpi_weight = fields.Float(string='Trọng số KPI tháng (%)', required=True)
    kpi_target = fields.Float(string='KPI mục tiêu tháng', required=True)
    kpi_actual = fields.Float(string='KPI thực tế tháng', readonly=True, compute='_compute_kpi_actual')
    kpi_score = fields.Float(string='Điểm KPI tháng', compute='_compute_kpi_score', store=True, readonly=True)
    _sql_constraints = [
        ('employee_task_month_unique',
         'unique(employee_id, task_id, task_id)',
         'Nhân viên không được có 2 KPI cùng một tháng cho cùng công việc!')
    ]
    # ====== Compute task_line_ids theo employee ======
    @api.depends('task_id', 'employee_id')
    def _compute_task_lines_for_employee(self):
        for record in self:
            if record.task_id and record.employee_id:
                record.task_line_ids = record.task_id.task_line_ids.filtered(
                    lambda l: l.task_performer == record.employee_id
                )
            else:
                record.task_line_ids = self.env['kpi.task.line']

    # ====== Compute name ======
    @api.depends('task_line_ids', 'employee_id', 'task_id')
    def _compute_name(self):
        for record in self:
            if record.task_id and record.employee_id:
                record.name = f"KPI tháng {record.task_id.kpi_month} - {record.employee_id.name}"
            else:
                record.name = "KPI tháng - Chưa có nhân viên"

    # ====== Compute KPI actual ======
    @api.depends('task_line_ids')
    def _compute_kpi_actual(self):
        for record in self:
            if not record.task_line_ids:
                record.kpi_actual = 0.0
            else:
                task_score = record._kpi_task_score() or 0.0
                discipline_score = record._kpi_discipline() or 0.0
                record.kpi_actual = task_score * 0.7 + discipline_score * 0.3
                record.kpi_actual = fields.float_round(record.kpi_actual, precision_digits=2)


    # ====== Compute KPI score ======
    @api.depends("kpi_actual", "kpi_target", "kpi_weight")
    def _compute_kpi_score(self):
        for record in self:
            if record.kpi_actual > 0:
                record.kpi_score = record._calculate_kpi_score()

    def _calculate_kpi_score(self):
        self.ensure_one()
        if not self._is_kpi_input_valid():
            return 0.0
        score = (self.kpi_actual / self.kpi_target) * self.kpi_weight
        return self._apply_kpi_score_limit(score)

    def _is_kpi_input_valid(self):
        self.ensure_one()
        return self.kpi_target > 0 and self.kpi_weight > 0 and self.kpi_actual >= 0

    def _apply_kpi_score_limit(self, score):
        self.ensure_one()
        max_score = self.kpi_weight * 1.2
        return min(max(score, 0.0), max_score)

    # ====== Discipline KPI ======
    def _kpi_discipline(self):
        self.ensure_one()
        if not self.employee_id:
            return 0.0

        list_attendance = self.get_attendance_for_task(self.employee_id.id)
        score = 100.0
        for line in list_attendance:
            if line.state == 'late':
                score -= 5
            if line.state == 'early_leave':
                score -= 5
        return max(score, 0.0)

    # ====== Task KPI ======
    def _kpi_task_score(self):
        self.ensure_one()
        if not self.employee_id:
            return 0.0

        list_task_lines = self.get_task_lines_for_employee(self.employee_id.id)
        if not list_task_lines:
            return 100.0

        score = 100.0
        deduction_score = score / len(list_task_lines)
        for line in list_task_lines:
            if line.state != 'done':
                score -= deduction_score
        return max(score, 0.0)

    # ====== Get attendance ======
    def get_attendance_for_task(self, employee_id=None, month=None, year=None):
        self.ensure_one()
        if not self.task_line_ids:
            return self.env['hr.attendance']

        today = datetime.today()
        month = month or int(self.task_id.kpi_month)
        year = year or today.year

        start_date = datetime(year, month, 1)
        end_date = start_date + relativedelta(months=1, days=-1)

        Attendance = self.env['hr.attendance']
        records = Attendance.search([
            ('employee_id', '=', employee_id or self.employee_id.id),
            ('check_in', '>=', start_date),
            ('check_in', '<=', end_date),
        ])
        return records

    # ====== Get task lines ======
    def get_task_lines_for_employee(self, employee_id=None):
        self.ensure_one()
        if not self.task_line_ids:
            return self.env['kpi.task.line']

        TaskLine = self.env['kpi.task.line']
        records = TaskLine.search([
            ('id', 'in', self.task_line_ids.ids),
            ('task_performer', '=', employee_id or self.employee_id.id),
            ('task_id', '=', self.task_id.id),
        ])
        return records
