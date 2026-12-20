from odoo import models, fields, api
from odoo.exceptions import ValidationError

class LeasePayment(models.Model):
    _name = 'lease.payment'
    _description = 'Lease Payment'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'due_date desc, id desc'

    name = fields.Char(string='Lease Reference',
                       required=True, readonly=True, default='New')
    lease_id = fields.Many2one(
        'real_estate.lease', string='Lease', required=True, ondelete='cascade',domain="[('state','=','active')]")
    due_date = fields.Date(string='Due Date', required=True, tracking=True)
    amount = fields.Float(string='Amount Due', required=True, tracking=True)
    payment_date = fields.Date(string='Payment Date', tracking=True)
    real_estate_payment_methods_id = fields.Many2one(
        'real_estate_payment_methods', string='Payment Method',)

    @api.model
    def create(self,vals):
        if vals.get('name', 'New') == 'New':
            vals['name'] = self.env['ir.sequence'].next_by_code(
                    'lease.payment')
        return super(LeasePayment, self).create(vals)

    @api.constrains('real_estate_payment_methods_id','lease_id')
    def _check_payment_method(self):
        for record in self:
            if record.real_estate_payment_methods_id:
                if record.real_estate_payment_methods_id.id != record.lease_id.tenant_id.prefered_payment_method_id.id:
                    raise ValidationError("This is not the prefered method for this tenant")
