from odoo import models, fields, api
from odoo.exceptions import UserError
from datetime import timedelta


class MaintenanceRequest(models.Model):
    _name = 'maintenance.request'
    _description = 'Property Maintenance Request'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(readonly=True)
    property_id = fields.Many2one(related='lease_id.property_id', store=True)
    lease_id = fields.Many2one(
        'real_estate.lease', domain="[('state','=','active')]")
    tenant_id = fields.Many2one(related='lease_id.tenant_id', store=True)

    issue_type = fields.Selection([
        ('plumbing', 'Plumbing'),
        ('electrical', 'Electrical'),
        ('air_condition', 'Air Condition'),
        ('appliance', 'Appliance'),
        ('other', 'Other')
    ], required=True)
    description = fields.Text(required=True, tracking=True)
    urgency = fields.Selection([
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('emergency', 'Emergency')
    ], default='medium', required=True)

    state = fields.Selection([
        ('draft', 'Draft'),
        ('submitted', 'Submitted'),
        ('assigned', 'Assigned'),
        ('in_progress', 'In Progress'),
        ('done', 'Completed'),
        ('cancelled', 'Cancelled')
    ], default='draft', tracking=True)

    assigned_to = fields.Many2one('res.users', string='Assigned To')
    scheduled_date = fields.Date(string="Scheduled Date",onchange="_onchange_scheduled_date")
    completion_date = fields.Date()
    actual_cost = fields.Float()
    total_cost = fields.Float(
        compute='_compute_total_cost', string='Total Cost')
    preferred_date = fields.Date(string='Preferred Maintenance Date')
    tenant_phone = fields.Char(string='Tenant Contact Phone')

    @api.depends('total_cost', 'actual_cost')
    def _compute_total_cost(self):
        for record in self:
            record.total_cost = record.actual_cost * 1.3

    # @api.onchange('scheduled_date')
    # def _onchange_scheduled_date(self):
    #     if self.scheduled_date <= fields.Date.today():
    #         raise UserError("Scheduled date cannot be today or in the past.")
    
    # @api.model
    # def write(self, vals):
    #     for record in self:
    #         scheduled_date = vals.get('scheduled_date', record.scheduled_date)

    #         scheduled_date = fields.Date.to_date(scheduled_date)

    #         if scheduled_date <= fields.Date.today():
    #             raise UserError("Scheduled date cannot be today or in the past.")

    #     return super().write(vals)

    @api.model
    def create(self,vals):
        if vals.get('name', 'New') == 'New':
            vals['name'] = self.env['ir.sequence'].next_by_code(
                    'maintenance.request')
        return super(MaintenanceRequest, self).create(vals)

    def _cron_auto_complete_task(self):
        """Scheduled action - expire leases whose end date has passed"""
        today = fields.Date.today()
        tomorrow = today + timedelta(days=1)
        not_completed_tasks = self.search([
            ('state', '!=','done'),
        ])
        for task in not_completed_tasks:
            if task.scheduled_date:
                if task.scheduled_date < today:
                    task.write({'state' : 'done'})
            else:
                task.write({'scheduled_date' : tomorrow})
        
    def _cron_auto_send_requests(self):
        tomorrow = fields.Date.today() + timedelta(days=1)
        user_maintenance_tasks = self.search([
            ('scheduled_date', '=', tomorrow),
            ('assigned_to', '!=', False),
        ])
        template = self.env.ref(
            'real_estate.email_template_tasks_upcoming',
            raise_if_not_found=False
        )
        if not template:
            return
        assigned_users = user_maintenance_tasks.mapped('assigned_to')
        for user in assigned_users:
            if not user.email:
                continue
            user_tasks = self.search([
                ('assigned_to', '=', user.id),
                ('scheduled_date', '=', tomorrow),
            ])
            if user_tasks:
                template.send_mail(user_tasks[0].id, force_send=True)
                for task in user_tasks:
                    task.message_post(
                        body=f"Email sent to {user.name}"
                    )
