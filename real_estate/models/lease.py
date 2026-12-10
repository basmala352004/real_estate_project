from odoo import models, fields, api
from odoo.exceptions import UserError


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