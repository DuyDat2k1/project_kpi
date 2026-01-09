# -*- coding: utf-8 -*-
from odoo import api, fields, models


class ProjectProject(models.Model):
    _inherit = "project.project"
    year = fields.Integer(
        string="Năm kế hoạch",
        required=True
    )

    department_id = fields.Many2one(
        comodel_name="hr.department",
        string="Phòng ban",
        required=True
    )

    kpi_year_target = fields.Float(
        string="KPI mục tiêu năm"
    )

    kpi_year_score = fields.Float(
        string="KPI đạt được",
        compute="_compute_kpi_year_score",
        store=True,
        readonly=True
    )

    kpi_year_percent = fields.Float(
        string="Tỷ lệ hoàn thành (%)",
        compute="_compute_kpi_year_percent",
        store=True,
        readonly=True
    )

    @api.depends("task_ids.month_kpi_score")
    def _compute_kpi_year_score(self):
        """Tổng hợp KPI năm từ các task KPI tháng."""
        self.ensure_one()
        print("Computing KPI year score for project:", self.task_ids.mapped("month_kpi_score"))
        self.kpi_year_score = sum(
            self.task_ids.mapped("month_kpi_score")
        )

    @api.depends("kpi_year_score", "kpi_year_target")
    def _compute_kpi_year_percent(self):
        """Tính % hoàn thành KPI năm."""
        for project in self:
            if project.kpi_year_target > 0:
                project.kpi_year_percent = (
                    project.kpi_year_score / project.kpi_year_target
                ) * 100
            else:
                project.kpi_year_percent = 0.0
