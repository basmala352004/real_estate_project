from odoo import models, fields, api
from odoo.exceptions import UserError
from odoo.exceptions import ValidationError


class Lease(models.Model):
    _name = 'real_estate.lease'
    _description = 'Property Lease Agreement'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(string='Lease Reference',
                       required=True, readonly=True, default='New', tracking=True)
    property_id = fields.Many2one(
        'real_estate.property',
        string='Property',
        required=True,
        ondelete='cascade',  # If property deleted, delete lease too
        index=True,
        tracking=True
    )
    tenant_id = fields.Many2one(
        'real_estate.tenant',
        string='Tenant',
        required=True,
        ondelete='cascade',
        index=True,
        tracking=True
    )
    start_date = fields.Date(string='Start Date')
    end_date = fields.Date(string='End Date', required=True)
    monthly_rent = fields.Float(string='Monthly Rent', required=True)
    deposit_paid = fields.Float(string='Deposit Paid')
    notes = fields.Char(string='notes')
    active = fields.Boolean(string='Active', default=True, index=True)

    state = fields.Selection([
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('at_risk', 'At Risk'),
        ('expired', 'Expired'),
        ('cancelled', 'Cancelled'),
    ], string='Status', default='draft', required=True)
    
    created_by = fields.Many2one("res.users", string="Created_by")
    duration_months = fields.Integer(string='Duration (Months)', compute='_compute_duration', store=True)
    is_active = fields.Boolean(string='Currently Active', compute='_compute_is_active')

    total_payments = fields.Integer(string="Total Payments", compute="_compute_total_payments")
    total_maintenance_amount = fields.Integer(string="Total Maintenance Amount", compute="_compute_maintenance_amount")
    request_ids = fields.One2many("maintenance.request", "lease_id", string="Maintenance")
    payment_ids = fields.One2many("lease.payment", "lease_id", string="Payments")
    currency_id = fields.Many2one('res.currency', string='Currency', default=lambda self: self.env.company.currency_id)

    @api.depends('request_ids.total_cost')
    def _compute_maintenance_amount(self):
        for record in self:
            record.total_maintenance_amount = sum(record.request_ids.mapped('total_cost'))

    @api.depends('payment_ids.amount')
    def _compute_total_payments(self):
        for record in self:
            record.total_payments = sum(record.payment_ids.mapped('amount'))

    def mark_at_risk(self):
        for record in self:
            record.write({'state': 'at_risk'})

    def mark_active(self):
        for record in self:
            record.write({'state': 'active'})

    def mark_draft(self):
        for record in self:
            record.write({'state': 'draft'})

    def get_tenant_name(self):
        for record in self:
            tenant_name = record.tenant_id.name
            record.write({'notes': 'Tenant name is ' + tenant_name})

    @api.model
    def create(self, vals):
        """Override create to generate lease reference"""
        # if vals.get('name', 'New') == 'New':
        vals['name'] = self.env['ir.sequence'].next_by_code(
            'real_estate.lease')
        vals['start_date'] = fields.Date.today()
        # if vals.get('monthly_rent') == 0:
        #     raise UserError("Monthly rent cant be zero")
        property = self.env['real_estate.property'].browse(vals.get('property_id'))
        tenant = self.env['real_estate.tenant'].browse(vals.get('tenant_id'))
        vals['monthly_rent'] = property.price

        if self.env.user.has_group('real_estate.group_tenant'):
            vals['deposit_paid'] = 0.1 * vals.get('monthly_rent')
            vals['notes'] = 'This user is a User'
        elif self.env.user.has_group('real_estate.group_tenant_manager'):
            vals['deposit_paid'] = 0.2 * vals.get('monthly_rent')
            vals['notes'] = 'This user is a Manager'
        return super(Lease, self).create(vals)

    @api.depends('start_date', 'end_date')
    def _compute_duration(self):
        """Calculate lease duration in months"""
        for record in self:
            if record.start_date and record.end_date:
                duration = record.end_date - record.start_date
                record.duration_months = int(duration.days / 30)
            else:
                record.duration_months = 0

    @api.depends('start_date', 'end_date', 'state')
    def _compute_is_active(self):
        """Check if lease is currently active"""
        today = fields.Date.today()
        for record in self:
            if record.state == 'active' and record.start_date and record.end_date:
                record.is_active = record.start_date <= today <= record.end_date
            else:
                record.is_active = False

    @api.onchange('monthly_rent')
    def _onchange_monthly_rent(self):
        """Set deposit as one month rent."""
        if self.monthly_rent and not self.deposit_paid:
            self.deposit_paid = self.monthly_rent

    next_payment_date = fields.Date(string='Next Payment Date')
    last_reminder_sent = fields.Date(string='Last Reminder Sent', readonly=True)

    def send_reminder_email(self):
        template_xml_id = 'real_estate.email_template_payment_upcoming'
        if not template_xml_id:
            return
            
        template = self.env.ref(template_xml_id, raise_if_not_found=False)
        if not template:
            return

        for lease in self:
            if not lease.tenant_id.email:
                lease.message_post(body="Could not send reminder: Tenant has no email.")
                continue
            template.send_mail(lease.id, force_send=True)
            lease.last_reminder_sent = fields.Date.today()

    def _cron_auto_expire_leases(self):
        """Scheduled action - expire leases whose end date has passed"""
        today = fields.Date.today()
        expired_leases = self.search([
            ('end_date', '<', today),
        ])
        for lease in expired_leases:
            lease.write({'state': 'expired'})

    # === VALIDATION ===
    @api.constrains('start_date', 'end_date')
    def _check_dates(self):
        """Ensure end date is after start date"""
        for record in self:
            if record.start_date and record.end_date:
                if record.end_date <= record.start_date:
                    raise ValidationError("End date must be after start date")

    def action_print_lease_summary(self):
        self.ensure_one()
        return self.env.ref('real_estate.action_report_lease_summary').report_action(self)

