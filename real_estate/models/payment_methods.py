from odoo import models, fields, api

class PaymentMethods(models.Model):
    _name = 'real_estate_payment_methods'
    _description = 'Payment Method'

    name = fields.Char(string='Payment Method', required=True, default='New')