from odoo import models,fields,api

class PaymentWizard(models.TransientModel):
    _name = 'payment.wizard'
    _description = 'Payment Wizard'

    name = fields.Char(string='Lease Reference',
                        required=True, readonly=True, default='New')
    lease_id = fields.Many2one(
        'real_estate.lease', string='Lease', required=True, ondelete='cascade',domain="[('state','=','active')]")
    due_date = fields.Date(string='Due Date', required=True, tracking=True)
    amount = fields.Float(string='Amount Due', required=True, tracking=True)
    payment_date = fields.Date(string='Payment Date', tracking=True)
    real_estate_payment_methods_id = fields.Many2one(
        'payment.method', string='Payment Method',)

    
    def action_submit_request(self):
        self.ensure_one()
        
        lease_payment = self.env['lease.payment'].create({
            'real_estate_payment_methods_id': self.real_estate_payment_methods_id.id,
            'lease_id': self.lease_id.id,
            'name': self.name,
            'due_date': self.due_date,
            'amount': self.amount,
            'payment_date': self.payment_date,
        })

        return {
           'type': 'ir.actions.act_window',
           'res_model': 'lease.payment',
           'res_id': lease_payment.id,
           'views': [(False, 'form')],
           'target': 'current',
        }