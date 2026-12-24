from odoo import models, fields, api
from odoo.exceptions import UserError
from odoo.exceptions import AccessError, AccessError
from odoo.exceptions import ValidationError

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

    lease_ids = fields.One2many("real_estate.lease", "tenant_id", string="Leases")
    paid_amount = fields.Integer(string="Paid Amount", compute="_compute_paid_amount")
    user_id = fields.Many2one('res.users', string='Related User', index=True)
    prefered_payment_method_id = fields.Many2one('real_estate_payment_methods',string='Prefered Payment Method')
    currency_id = fields.Many2one('res.currency', string='Currency', default=lambda self: self.env.company.currency_id)
    external_id = fields.Text(required=False)
    from_api = fields.Boolean(readonly=True)

    @api.depends('lease_ids.state', 'lease_ids.monthly_rent')
    def _compute_paid_amount(self):
        for record in self:
            active_leases = record.lease_ids.filtered(
                lambda l: l.state == 'active'
            )
            record.paid_amount = sum(active_leases.mapped('monthly_rent'))

    @api.onchange('property_type')
    def _onchange_property_type(self):
        for record in self:
            record.notes = "Property type is: " + record.property_type

    def get_tenant_name(self):
        for i in self:
            if i.active:
                i.write({'notes': 'Is Active'})
            else:
                i.write({'notes': 'My name is ' + i.name + ' and i am not active :('})

    # def calculate_age(self, date_of_birth):
    #     date_of_birth = fields.Date.to_date(date_of_birth)
    #     today = fields.Date.today()
    #     age = today.year - date_of_birth.year
    #     if (today.month, today.day) < (date_of_birth.month, date_of_birth.day):
    #         age -= 1
    #     return age


    # @api.model
    # def create(self, vals):
    #     vals['age'] = self.calculate_age(vals.get('date_of_birth'))
    #     if not vals.get('email'):
    #         raise UserError("Email is required")
    #     return super(Tenant, self).create(vals)

    # @api.model
    # def write(self, vals):
    #     for record in self:
    #         date_of_birth = vals.get('date_of_birth', record.date_of_birth)
    #         age = self.calculate_age(date_of_birth)
    #         if age < 20:
    #             raise ValidationError("Age Cant be less than 20")
    #         vals['age'] = age
    #     return super(Tenant, self).write(vals)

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

    def action_view_leases(self):
        self.ensure_one()
        return {
            'name': ('Leases'),
            'type': 'ir.actions.act_window',
            'res_model': 'real_estate.lease',
            'view_mode': 'kanban,tree,form',
            'domain': [('tenant_id', '=', self.id)],
        }

    _sql_constraints = [
        ('email_unique', 'UNIQUE(email)', 'Email must be unique! This email is already registered.'),
    ]
    @api.constrains('phone','mobile')
    def _available_from(self):
        for record in self:
            if record.phone and record.mobile:
                if record.phone == record.mobile:
                    raise ValidationError("Phone number and mobile number cant be the same")

    def action_print_tenant_summary(self):
        self.ensure_one()
        return self.env.ref('real_estate.action_report_tenant_summary').report_action(self)
    