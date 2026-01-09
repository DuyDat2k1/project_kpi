from odoo import models, fields, api
import pytz
from datetime import datetime

class HrAttendance(models.Model):
    _inherit = 'hr.attendance'
    
    state = fields.Selection([
        ('on_time', 'On Time'),
        ('late', 'Late'),
        ('early_leave', 'Early Leave'),
    ], compute='_compute_state', store=True)
    
    def _get_timezone(self):
        """Get timezone from calendar or company"""
        self.ensure_one()
        contract = self.employee_id.contract_id
        if contract and contract.resource_calendar_id:
            tz_name = contract.resource_calendar_id.tz
            if tz_name:
                return pytz.timezone(tz_name)
        if self.employee_id.company_id.resource_calendar_id:
            tz_name = self.employee_id.company_id.resource_calendar_id.tz
            if tz_name:
                return pytz.timezone(tz_name)
        
        # Default to user timezone
        return pytz.timezone(self.env.user.tz or 'UTC')
    
    def _to_local_time(self, dt_utc):
        """Convert UTC datetime to local timezone"""
        if not dt_utc:
            return None
        
        tz = self._get_timezone()
        
        # Make UTC datetime timezone-aware
        dt_aware = pytz.utc.localize(dt_utc)
        
        # Convert to local timezone
        return dt_aware.astimezone(tz)
    
    def _datetime_to_float_hour(self, dt):
        """Convert datetime to float hour"""
        if not dt:
            return None
        return dt.hour + dt.minute / 60 + dt.second / 3600
    
    @api.depends('check_in', 'check_out', 'employee_id')
    def _compute_state(self):
        for rec in self:
            rec.state = 'on_time'
            # Check chưa checkout
            if not rec.check_out:
                rec.state = 'early_leave'
                continue
            
            # Get calendar
            contract = rec.employee_id.contract_id
            calendar = contract.resource_calendar_id if contract else None
            
            if not calendar:
                continue
            
            # Convert to local time
            check_in_local = rec._to_local_time(rec.check_in)
            check_out_local = rec._to_local_time(rec.check_out)
            
            if not check_in_local:
                continue
            
            # Get weekday
            weekday = str(check_in_local.weekday())
            
            # Get shifts for this day
            shifts = self.env['resource.calendar.attendance'].search([
                ('calendar_id', '=', calendar.id),
                ('dayofweek', '=', weekday),
                ('day_period', '!=', 'lunch')
            ])
            
            if not shifts:
                continue
            
            # Working hours
            work_start = min(shifts.mapped('hour_from'))
            work_end = max(shifts.mapped('hour_to'))
            
            # Check-in/out hours
            check_in_hour = rec._datetime_to_float_hour(check_in_local)
            check_out_hour = rec._datetime_to_float_hour(check_out_local)  
           
            if check_in_hour > work_start + 0.08:  # 6 phút tolerance
                rec.state = 'late'
            elif check_out_hour and check_out_hour < work_end - 0.1:
                rec.state = 'early_leave'
            else:
                rec.state = 'on_time'
             