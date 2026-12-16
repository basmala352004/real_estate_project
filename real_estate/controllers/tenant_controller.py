from odoo import http
from odoo.http import request
from werkzeug.urls import url_quote


class TenantController(http.Controller):

    @http.route('/tenants', type='http', auth='public', website=True)
    def tenant_listing(self, **kw):

        # Get filter parameters
        property_type = kw.get('property_type')
        city = kw.get('city')

        # Build search domain
        domain = [('active', '=', True)]

        if property_type:
            domain.append(('property_type', '=', property_type))

        if city:
            domain.append(('city', 'ilike', city))

        # Fetch tenants
        tenant = request.env['real_estate.tenant'].sudo()
        tenants = tenant.search(
            domain,
            order='date_joined desc',
            limit=20
        )

        # Get property types for dropdown
        property_type_selection = tenant._fields['property_type'].selection
        property_types = [
            {'id': k, 'name': v}
            for k, v in property_type_selection
        ]

        return request.render('real_estate.tenant_listing_page', {
            'tenants': tenants,
            'property_types': property_types,
            'search_filters': kw,
        })

    @http.route([
        '/tenant/<int:tenant_id>',
        '/tenant/<int:tenant_id>/<slug>'
    ], type='http', auth='public', website=True)
    def tenant_detail(self, tenant_id, slug=None, **kw):

        tenant = request.env['real_estate.tenant'].sudo()
        tenant_obj = tenant.browse(tenant_id)

        if not tenant_obj.exists() or not tenant_obj.active:
            return request.redirect('/tenants')

        # Generate slug
        correct_slug = url_quote(
            tenant_obj.name.lower().replace(' ', '-')
        )

        if slug != correct_slug:
            return request.redirect(
                f'/tenant/{tenant_id}/{correct_slug}'
            )

        # Get similar tenants
        similar_domain = [
            ('id', '!=', tenant_id),
            ('active', '=', True),
            ('property_type', '=', tenant_obj.property_type),
            ('city', '=', tenant_obj.city),
        ]

        similar_tenants = tenant.search(
            similar_domain,
            limit=4
        )

        return request.render('real_estate.tenant_detail_page', {
            'tenant': tenant_obj,
            'similar_tenants': similar_tenants,
        })

    @http.route(
        '/tenant/<int:tenant_id>/request-viewing',
        type='json',
        auth='public',
        methods=['POST'],
        csrf=False
    )
    def request_viewing(self, tenant_id, **kw):

        try:
            name = kw.get('name')
            email = kw.get('email')
            phone = kw.get('phone')
            preferred_date = kw.get('preferred_date')
            message = kw.get('message', '')

            if not all([name, email, phone]):
                return {
                    'success': False,
                    'error': 'Missing required fields'
                }

            # Create CRM lead if CRM is installed
            if request.env['ir.module.module'].sudo().search([
                ('name', '=', 'crm'),
                ('state', '=', 'installed')
            ]):
                request.env['crm.lead'].sudo().create({
                    'name': f'Tenant Viewing Request - {tenant_id}',
                    'type': 'opportunity',
                    'partner_name': name,
                    'email_from': email,
                    'phone': phone,
                    'description': f"""
                        Preferred Date: {preferred_date}
                        Message: {message}
                        Tenant ID: {tenant_id}
                    """,
                })

            return {
                'success': True,
                'message': 'Request submitted successfully'
            }

        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }