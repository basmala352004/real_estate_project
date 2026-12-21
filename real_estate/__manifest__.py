# -*- coding: utf-8 -*-
{
    'name': "real_estate",

    'summary': "Short (1 phrase/line) summary of the module's purpose",

    'description': """
Long description of module's purpose
    """,

    'author': "My Company",
    'website': "https://www.yourcompany.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/15.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base', 'crm', 'mail', 'website','portal','base_automation'],

    # always loaded
    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',
        'data/data.xml',
        'data/website_menu_data.xml',
        'data/mail_template_data.xml',
        'data/lease_automation.xml',
        'report/report_action.xml',
        'report/property_template.xml',
        'report/tenant_template.xml',
        'report/lease_template.xml',
        'views/views.xml',
        'views/templates.xml',
        'views/property_views.xml',
        'views/portal_templates.xml',
        'views/payment_portal_templates.xml',
        'views/request_portal_templates.xml',
        'views/property_templates.xml',
        'views/tenant_templates.xml',
        'views/tenant_view.xml',
        'wizards/mainentance_request_wizard_view.xml',
        'wizards/payment_wizard_view.xml',
        'wizards/bulk_change_lease_state.xml',
        'wizards/bulk_assign_wizard_view.xml',
        'views/lease_views.xml',
        'views/contact_view.xml',
        'views/lease_payment_view.xml',
        'views/payment_methods_view.xml',
        'views/maintenance_view.xml',
        'views/menu.xml',
        'views/crm_lead_views.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo/demo.xml',
    ],
    'external_dependencies': {
        'python': ['xlsxwriter'],  # or 'openpyxl'
    }, 
}
