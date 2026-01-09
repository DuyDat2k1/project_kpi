from odoo import api, fields, models

class KpiMonthlyEmployeeReport(models.AbstractModel):
    _name = "report.project_kpi.kpi_monthly_employee_report"
    _description = "Báo cáo KPI tháng theo nhân viên"

    @api.model
    def _get_report_values(self, docids, data=None):
        docs = self.env['kpi.monthly.employee'].browse(docids)
        return {
            'doc_ids': docids,
            'doc_model': 'kpi.monthly.employee',
            'docs': docs,
        }