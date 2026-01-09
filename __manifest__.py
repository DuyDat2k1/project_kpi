{
    "name": "Project KPI",
    "version": "1.0",
    "summary": "KPI tháng & kế hoạch năm dựa trên Project & Task",
    "category": "Project",
    "author": "Intern Odoo",
    "depends": [
        "project", "hr","hr_attendance","hr_work_entry"
        ],
    'assets': {
    'web.assets_backend': [
        'project_kpi/static/src/css/task_view.css',
    ],
},
    "data": [
        "security/ir.model.access.csv",
        "security/ir_security_task_line.xml",
        "views/project_view.xml",
        "views/task_view.xml",
        "views/project_task_kpi_pivot.xml",
        "views/project_task_kpi_tree.xml",
        "views/project_task_kpi_grap.xml",
        "views/project_task_kpi_action.xml",
        "views/project_kpi_menu.xml",
        "views/resource_calendar_views.xml",
        "views/hr_attendance_view.xml",
        "views/task_line_view.xml",
        "views/kpi_monthly_employee_view.xml",
        'reports/kpi_monthly_employee.xml',
        'views/kpi_monthly_employee_report.xml',
        
    ],
    "installable": True,
    "application": False,
}
