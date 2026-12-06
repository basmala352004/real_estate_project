from odoo import models, fields, api

class Lease(models.Model):
    _name = 'real_estate.lease'
    _description = 'Property Lease Agreement'
    
    name = fields.Char(string='Lease Reference', required=True, readonly=True, default='New')
    property_id = fields.Many2one(
        'real_estate.property',
        string='Property',
        required=True,
        ondelete='cascade',  # If property deleted, delete lease too
        index=True
    )
    tenant_id = fields.Many2one(
        'real_estate.tenant',
        string='Tenant',
        required=True,
        ondelete='cascade',
        index=True
    )
    start_date = fields.Date(string='Start Date', required=True)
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

    def mark_at_risk(self):
        for record in self:
            record.write({'state':'at_risk'})

    def mark_active(self):
        for record in self:
            record.write({'state':'active'})

    def mark_draft(self):
        for record in self:
            record.write({'state':'draft'})

    def get_tenant_name(self):
        for record in self:
            tenant_name = record.tenant_id.name
            record.write({'notes': 'Tenant name is ' + tenant_name})