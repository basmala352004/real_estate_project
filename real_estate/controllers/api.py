import odoo
from odoo import http, fields
from odoo.http import request
import json
import hmac
from functools import wraps

class RealEstateAPI(http.Controller):

    @http.route('/api/properties/<int:property_id>', type='http', auth='public', methods=['GET'], csrf=False)
    # @validate_token
    def get_property(self, property_id):
        """
        GET http://localhost:8017/api/properties/23
        """
        try:
            prop = request.env['real_estate.property'].sudo().browse(property_id)
            
            if not prop.exists():
                return request.make_response(
                    json.dumps({'status': 'error', 'message': 'Property not found'}),
                    headers={'Content-Type': 'application/json'}
                )
            data = {
                'status': 'success',
                'data': {
                    'id': prop.id,
                    'name': prop.name,
                    'description': prop.description,
                    'price': prop.price,
                    'state': prop.state if hasattr(prop, 'state') else ('available' if prop.available else 'rented')
                }
            }
            return request.make_response(
                json.dumps(data),
                headers={'Content-Type': 'application/json'}
            )
        except Exception as e:
            return request.make_response(
                json.dumps({'status': 'error', 'message': str(e)}),
                headers={'Content-Type': 'application/json'}
            )
        
    @http.route('/api/tenant/<int:tenant_id>', type='http', auth='public', methods=['GET'], csrf=False)
    # @validate_token
    def get_tenant(self, tenant_id):
        """
        GET http://localhost:8017/api/tenant/23
        """
        try:
            t = request.env['real_estate.tenant'].sudo().browse(tenant_id)
            
            if not t.exists():
                return request.make_response(
                    json.dumps({'status': 'error', 'message': 'Tenant not found'}),
                    headers={'Content-Type': 'application/json'}
                )
            data = {
                'status': 'success',
                'data': {
                    'id': t.id,
                    'name': t.name,
                    'email': t.email,
                    'date_joined': t.date_joined.isoformat(),
                }
            }
            return request.make_response(
                json.dumps(data),
                headers={'Content-Type': 'application/json'}
            )
        except Exception as e:
            return request.make_response(
                json.dumps({'status': 'error', 'message': str(e)}),
                headers={'Content-Type': 'application/json'}
            )
    
    @http.route('/api/lease/<int:lease_id>', type='http', auth='public', methods=['GET'], csrf=False)
    # @validate_token
    def get_lease(self, lease_id):
        """
        GET http://localhost:8017/api/lease/23
        """
        try:
            lease = request.env['real_estate.lease'].sudo().browse(lease_id)
            
            if not lease.exists():
                return request.make_response(
                    json.dumps({'status': 'error', 'message': 'Lease not found'}),
                    headers={'Content-Type': 'application/json'}
                )
            maintenance_requests = lease.request_ids

            maintenance_data = []

            for m in maintenance_requests:
                maintenance_data.append({
                    'name': m.name
                })
                
            payments = lease.payment_ids

            payments_data = []

            for m in payments:
                payments_data.append({
                    'name': m.name
                })

            data = {
                'status': 'success',
                'data': {
                    'id': lease.id,
                    'Tenant Name': lease.tenant_id.name,
                    'Property Name': lease.property_id.name,
                    'Start Date': lease.start_date.isoformat(),
                    'End Date': lease.end_date.isoformat(),
                    'Maintenance Requests': maintenance_data,
                    'Payments': payments_data,
                }
            }
            return request.make_response(
                json.dumps(data),
                headers={'Content-Type': 'application/json'}
            )
        except Exception as e:
            return request.make_response(
                json.dumps({'status': 'error', 'message': str(e)}),
                headers={'Content-Type': 'application/json'}
            )
    
    @http.route('/api/partner', type='http', auth='public', methods=['GET'], csrf=False)
    # @validate_token
    def get_contact(self):
        """
        GET http://localhost:8017/api/partner
        """
        try:
            partner = request.env['res.partner'].sudo().search([
            ('is_tenant', '=', True)
            ])
            
            if not partner.exists():
                return request.make_response(
                    json.dumps({'status': 'error', 'message': 'Partner not found'}),
                    headers={'Content-Type': 'application/json'}
                )
            data = {
                'status': 'success',
                'data': []
            }

            for p in partner:
                data['data'].append({
                    'id': p.id,
                    'Contact Name': p.name,
                })
            return request.make_response(
                json.dumps(data),
                headers={'Content-Type': 'application/json'}
            )
        except Exception as e:
            return request.make_response(
                json.dumps({'status': 'error', 'message': str(e)}),
                headers={'Content-Type': 'application/json'}
            )