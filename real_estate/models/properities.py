from odoo import models, fields, api
from odoo.addons.crm.populate.crm_lead import CrmLead
from odoo.exceptions import AccessError, AccessError
from odoo.exceptions import ValidationError


class Property(models.Model):
    _name = 'real_estate.property'
    _description = 'Real Estate Property'

    name = fields.Char(string='Property Name', required=True, index=True)
    description = fields.Text(string='Description')
    price = fields.Float(string='Monthly Rent', required=True)
    bedrooms = fields.Integer(string='Bedrooms', required=True)
    available = fields.Boolean(string='Available', default=True, index=True)
    square_feet = fields.Float(string="Square Feet")
    agent_id = fields.Many2one("res.users", string="Agent")
    property_type = fields.Selection([
        ('apartment', 'Apartment'),
        ('house', 'House'),
        ('villa', 'Villa'),
        ('commerical', 'Commerical'),
    ], string="Property Type", default="villa")
    lease_ids = fields.One2many(
        "real_estate.lease", "property_id", string="Leases")
    monthly_revenue = fields.Integer(
        string="Monthly Revenue", compute="_compute_monthly_revenue")
    image_1920 = fields.Image(string="Property Image",
                              max_width=1920, max_height=1920)
    bathrooms = fields.Integer(string='Bathrooms')
    created_date = fields.Date(
        string='Created Date', default=fields.Date.today, readonly=True)
    available_from = fields.Date(string='Available From')
    deposit_required = fields.Float(string='Security Deposit')
    currency_id = fields.Many2one('res.currency', string='Currency', default=lambda self: self.env.company.currency_id)
    external_id = fields.Text(required=False)
    from_api = fields.Boolean(readonly=True)

    @api.depends('lease_ids.state', 'lease_ids.monthly_rent')
    def _compute_monthly_revenue(self):
        for record in self:
            # This filters and sums - reads related records
            active_leases = record.lease_ids.filtered(
                lambda l: l.state != 'expired' and l.state != 'cancelled'
            )
            record.monthly_revenue = sum(active_leases.mapped('monthly_rent'))

    def mark_as_available(self):
        """Mark property as available"""
        for record in self:
            record.write(
                {'available': True, 'description': record.name + ' is now available for rent.'})

    def mark_as_occupied(self):
        """Mark property as occupied"""
        for record in self:
            record.write(
                {'available': False, 'description': record.name + ' is now occupied.'})

    def get_available_properties(self):
        available_properties = self.search([('available', '=', True)])
        properties = []
        for property in available_properties:
            properties.append(property.name)
        for record in self:
            for property in properties:
                record.write({'description': property})
                # record.write({'description': available_properties.mapped('name')})

    def copy(self, default=None):
        default = dict(default or {})
        default.update({
            'price': False,
        })
        return super().copy(default)

    def mark_as_available(self):
        """Mark property as available"""
        # if not self.env.user.has_group('real_estate.group_property_manager'):
        #     raise AccessError(
        #         "Only Property Managers can mark properties as available.")
        for record in self:
            record.write({'available': True})

    def action_view_leases(self):
        self.ensure_one()
        return {
            'name': ('Leases'),
            'type': 'ir.actions.act_window',
            'res_model': 'real_estate.lease',
            'view_mode': 'kanban,tree,form',
            'domain': [('property_id', '=', self.id)],
        }

    def _cron_auto_change_price(self):
        properties = self.search([])
        for property in properties:
            property.write({'price': property.price*1.1})

    # === VALIDATION ===
    @api.constrains('price')
    def _price(self):
        """Ensure monthly rent is not less than 0"""
        for record in self:
            if record.price:
                if record.price < 0:
                    raise ValidationError("Monthly Rent cant be less than zero")
    
    @api.constrains('bedrooms')
    def _bedrooms(self):
        """Ensure bedrooms is not less than 5"""
        for record in self:
            if record.bedrooms:
                if record.bedrooms < 5:
                    raise ValidationError("Bedrooms cant be less than 5")
    
    @api.constrains('available_from')
    def _available_from(self):
        """Ensure available from date is from tomorrow"""
        for record in self:
            if record.available_from:
                if record.available_from <= fields.Date.today():
                    raise ValidationError("Properties cant be available before tomorrow")


    def make_available(self):
        self.write({
            'available': True,
        })

    def action_print_property_summary(self):
        self.ensure_one()
        return self.env.ref('real_estate.action_report_property_summary').report_action(self)
