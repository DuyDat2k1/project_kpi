# models/resource_calendar.py
from odoo import models, fields, api
import logging

_logger = logging.getLogger(__name__)

class ResourceCalendar(models.Model):
    _inherit = 'resource.calendar'
    
    @api.model
    def create(self, vals):
        # Tạo record với attendance mặc định của Odoo
        record = super(ResourceCalendar, self).create(vals)
        
        # Kiểm tra có phải attendance mặc định của Odoo không
        # (có lunch break là dấu hiệu)
        has_default_lunch = record.attendance_ids.filtered(
            lambda a: a.day_period == 'lunch'
        )   
        if has_default_lunch:
            # Xóa hết attendance mặc định
            record.attendance_ids.unlink()
            
            # Tạo custom attendance
            self._create_custom_attendances(record)
        
        return record
    
    def _create_custom_attendances(self, record):
        """Tạo custom working hours"""
        weekdays = [
            ('0', 'Monday'),
            ('1', 'Tuesday'),
            ('2', 'Wednesday'),
            ('3', 'Thursday'),
            ('4', 'Friday'),
        ]
        
        # Thứ 2-6
        for day_num, day_name in weekdays:
            for period, start, end in [
                ('morning', 8.0, 12.0),
                ('afternoon', 13.50, 17.50)
            ]:
                self.env['resource.calendar.attendance'].create({
                    'name': f'{day_name} {period.capitalize()}',
                    'dayofweek': day_num,
                    'hour_from': start,
                    'hour_to': end,
                    'calendar_id': record.id,
                    'day_period': period,
                })
        
        # Thứ 7 tuần lẻ
        for period, start, end in [
            ('morning', 8.0, 12.0),
            ('afternoon', 13.50, 17.50)
        ]:
            self.env['resource.calendar.attendance'].create({
                'name': f'Saturday {period.capitalize()} (Odd Week)',
                'dayofweek': '5',
                'hour_from': start,
                'hour_to': end,
                'calendar_id': record.id,
                'week_type': '1',
                'day_period': period,
            })