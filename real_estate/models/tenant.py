from odoo import models, fields, api
from odoo.exceptions import UserError
from odoo.exceptions import AccessError, AccessError

class Tenant(models.Model):
    _name = 'real_estate.tenant'
    _description = 'Real Estate Tenant'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'name asc'
    
    # === CORE FIELDS ===
    name = fields.Char(string='Tenant Name', required=True, index=True, tracker=True)
    email = fields.Char(string='Email', index=True, tracker=True)
    phone = fields.Char(string='Phone Number')
    mobile = fields.Char(string='Mobile Number')
    city = fields.Char(string='City')
    date_joined = fields.Date(string='Date Joined', default=fields.Date.today, readonly=True)
    date_of_birth = fields.Date(string='Date of Birth')
    notes = fields.Text(string='Notes')
    active = fields.Boolean(string='Active', default=True)
    age = fields.Integer(string='Age')
    property_type = fields.Selection([
            ('apartment', 'Apartment'),
            ('house', 'House'),
            ('villa', 'Villa'),
            ('commerical', 'Commerical'),
        ], string="Property Type", default="villa")

    def get_tenant_name(self):
        for i in self:
            if i.active:
                i.write({'notes': 'Is Active'})
            else:
                i.write({'notes': 'My name is ' + i.name + ' and i am not active :('})

    def calculate_age(self, date_of_birth):
        date_of_birth = fields.Date.to_date(date_of_birth)
        today = fields.Date.today()
        age = today.year - date_of_birth.year
        if (today.month, today.day) < (date_of_birth.month, date_of_birth.day):
            age -= 1
        return age


    @api.model
    def create(self, vals):
        vals['age'] = self.calculate_age(vals.get('date_of_birth'))
        if not vals.get('email'):
            raise UserError("Email is required")
        return super(Tenant, self).create(vals)

    @api.model
    def write(self, vals):
        for record in self:
            date_of_birth = vals.get('date_of_birth', record.date_of_birth)
            vals['age'] = self.calculate_age(date_of_birth)
        return super(Tenant, self).write(vals)

    def copy(self, default=None):
        if self.property_type == 'villa':
            raise UserError("Cant copy a villa")
        default = dict(default or {})
        default.update({
            'notes' : 'not villa'
        })
        return super().copy(default)

    def get_tenant_name(self):
            if not self.env.user.has_group('real_estate.group_tenant_manager'):
                raise AccessError("Only Tenant Managers can get tenant names.")
            for record in self:
                record.write({'available': True})