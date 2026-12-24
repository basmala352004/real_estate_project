import odoo
from odoo import http, fields
from odoo.http import request
import json
import hmac
from functools import wraps
from datetime import datetime
import pytz

class RealEstateAPI(http.Controller):

    @http.route('/api/properties/<int:property_id>', type='http', auth='user', methods=['GET'], csrf=False)
    # @validate_token
    def get_property(self, property_id):
        """
        GET http://localhost:8017/api/properties/23
        """
        today = datetime.now(pytz.timezone('Africa/Cairo'))
        if today.weekday() == 2:
            return request.make_response(
                json.dumps({'status': 'success', 'message': 'Today is holiday'}),
                headers={'Content-Type': 'application/json'}
            )
        try:
            prop = request.env['real_estate.property'].browse(property_id)
            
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
        
    @http.route('/api/tenant/<int:tenant_id>', type='http', auth='user', methods=['GET'], csrf=False)
    # @validate_token
    def get_tenant(self, tenant_id):
        """
        GET http://localhost:8017/api/tenant/23
        """
        try:
            t = request.env['real_estate.tenant'].browse(tenant_id)
            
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
    
    @http.route('/api/lease/<int:lease_id>', type='http', auth='user', methods=['GET'], csrf=False)
    # @validate_token
    def get_lease(self, lease_id):
        """
        GET http://localhost:8017/api/lease/23
        """
        try:
            lease = request.env['real_estate.lease'].browse(lease_id)
            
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
    
    @http.route('/api/partner', type='http', auth='user', methods=['GET'], csrf=False)
    # @validate_token
    def get_contact(self):
        """
        GET http://localhost:8017/api/partner
        """
        try:
            partner = request.env['res.partner'].search([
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

    @http.route('/api/properties/create', type='json', auth='user', methods=['POST'], csrf=False)
    def create_property(self, **kwargs):
        try:
            params = kwargs.get('params', kwargs)
            if not params.get('name') or not params.get('price') or not params.get('external_id'):
                return {
                    'status': 'error',
                    'message': 'Name, External ID and price are required'
                }
            
            property_obj = request.env['real_estate.property'].create({
                'name': params.get('name'),
                'price': params.get('price'),
                'bedrooms': params.get('bedrooms', 0),
                'property_type': params.get('property_type', 'house'),
                'external_id': params.get('external_id'),
                'from_api': True
            })
            return {
                'status': 'success',
                'message': 'Property created successfully',
                'data': {
                    'property_id': property_obj.id,
                    'name': property_obj.name,
                    'external_id': property_obj.external_id,
                    'from_api': property_obj.from_api
                }
            }
        except Exception as e:
            return {
                'status': 'error',
                'message': str(e)
            }
    
    @http.route('/api/tenant/create', type='json', auth='user', methods=['POST'], csrf=False)
    def create_tenant(self, **kwargs):
        try:
            params = kwargs.get('params', kwargs)
            if not params.get('name') or not params.get('email') or not params.get('external_id'):
                return {
                    'status': 'error',
                    'message': 'Name, External ID and email are required'
                }
            
            tenant_obj = request.env['real_estate.tenant'].create({
                'name': params.get('name'),
                'email': params.get('email'),
                'phone': params.get('phone'),
                'city': params.get('city'),
                'external_id': True,
            })
            return {
                'status': 'success',
                'message': 'Tenant created successfully',
                'data': {
                    'tenant_id': tenant_obj.id,
                    'name': tenant_obj.name,
                    'external_id': tenant_obj.external_id,
                    'from_api': tenant_obj.from_api
                }
            }
        except Exception as e:
            return {
                'status': 'error',
                'message': str(e)
            }

    @http.route('/api/properties/<int:property_id>/mark_available', type='http', auth='user', methods=['POST'], csrf=False)
    # @validate_token
    def mark_property_as_available(self, property_id):
        """
        POST http://localhost:8017/api/properties/10/mark_available
        """
        try:
            prop = request.env['real_estate.property'].browse(property_id)

            if not prop.exists():
                return request.make_response(
                    json.dumps({'status': 'error', 'message': 'Property not found'}),
                    headers={'Content-Type': 'application/json'},
                    status=404
                )
            prop.mark_as_available()
            return request.make_response(
                json.dumps({'status': 'success', 'message': 'Property marked as available'}),
                headers={'Content-Type': 'application/json'}
            )
        except Exception as e:
            request.env.cr.rollback()
            return request.make_response(
                json.dumps({'status': 'error', 'message': str(e)}),
                headers={'Content-Type': 'application/json'},
                status=500
            )

    @http.route('/api/leases/mark_at_risk/<int:lease_id>', type='http', auth='user', methods=['POST'], csrf=False)
    # @validate_token
    def mark_lease_at_risk(self, lease_id):
        """
        POST http://localhost:8017/api/leases/mark_at_risk/10
        """
        try:
            l = request.env['real_estate.lease'].browse(lease_id)

            if not l.exists():
                return request.make_response(
                    json.dumps({'status': 'error', 'message': 'lease not found'}),
                    headers={'Content-Type': 'application/json'},
                    status=404
                )
            l.mark_at_risk()
            return request.make_response(
                json.dumps({'status': 'success', 'message': 'lease marked at risk'}),
                headers={'Content-Type': 'application/json'}
            )
        except Exception as e:
            request.env.cr.rollback()
            return request.make_response(
                json.dumps({'status': 'error', 'message': str(e)}),
                headers={'Content-Type': 'application/json'},
                status=500
            )

    @http.route('/api/payment/create', type='json', auth='user', methods=['POST'], csrf=False)
    def create_payment(self, **kwargs):
        try:
            params = kwargs.get('params', kwargs)
            if not params.get('lease_id') or not params.get('due_date') or not params.get('amount'):
                return {
                    'status': 'error',
                    'message': 'Name, External ID and email are required'
                }
            
            payment_obj = request.env['lease.payment'].create({
                'lease_id': params.get('lease_id'),
                'due_date': params.get('due_date'),
                'amount': params.get('amount')
            })
            return {
                'status': 'success',
                'message': 'payment created successfully'
            }
        except Exception as e:
            return {
                'status': 'error',
                'message': str(e)
            }

    @http.route('/api/properties/list', type='json', auth='user', methods=['POST'], csrf=False)
    def list_properties(self, **kwargs):
        try:
            params = kwargs
            domain = []
            if params.get('min_price'):
                domain.append(('price', '>=', params['min_price']))
            if params.get('max_price'):
                domain.append(('price', '<=', params['max_price']))
            if params.get('property_type'):
                domain.append(('property_type', '=', params['property_type']))
            
            properties = request.env['real_estate.property'].search(
                domain, 
            )
            data = []
            for prop in properties:
                data.append({
                    'id': prop.id,
                    'name': prop.name,
                    'price': prop.price,
                    'bedrooms': prop.bedrooms,
                    'property_type': prop.property_type,
                    'available': prop.available,
                })
            
            return {
                'status': 'success',
                'count': len(data),
                'data': data
            }
            
        except Exception as e:
            return {
                'status': 'error',
                'message': str(e)
            }
        
    @http.route('/api/tenants/list', type='json', auth='user', methods=['POST'], csrf=False)
    def list_tenants(self, **kwargs):
        try:
            phone = kwargs.get('phone')
            if not phone:
                return {'status': 'error', 'message': 'phone is required'}
            
            tenants = request.env['real_estate.tenant'].search(
                [('phone', 'ilike', phone)]
            )

            data = []
            for tenant in tenants:
                data.append({
                    'id': tenant.id,
                    'name': tenant.name,
                    'phone': tenant.phone,
                })

            return {
                'status': 'success',
                'count': len(data),
                'data': data
            }

        except Exception as e:
            return {
                'status': 'error',
                'message': str(e)
            }

    @http.route('/api/login', type='json', auth='public', methods=['POST'], csrf=False)
    def login(self, **kwargs):
        try:
            params = kwargs.get('params', kwargs) if kwargs else {}
            db = params.get('db') or request.db
            login = params.get('login')
            password = params.get('password')

            if not db or not login or password is None:
                return {
                    'status': 'error',
                    'message': 'db, login and password are required'
                }

            request.session.authenticate(db, login, password)
            if request.session.uid is None:
                return {
                    'status': 'error',
                    'message': 'Authentication failed'
                }
            print("request.session.uid:", request.session.uid)
            request.session.db = db
            registry = odoo.modules.registry.Registry(db)
            with registry.cursor() as cr:
                return {
                    'status': 'success',
                    'session_id': request.session.sid
                }

        except Exception as e:
            return {
                'status': 'error',
                'message': str(e)
            }