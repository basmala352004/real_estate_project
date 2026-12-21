from odoo import api, models
from datetime import datetime, timedelta

class TenantReportSummary(models.AbstractModel):
    _name = 'report.real_estate.report_tenant_summary'
    _description = 'Tenant Summary Report'

    @api.model
    def _get_report_values(self, docids, data=None):
        """
        Override to add custom data to report context
        """
        tenants = self.env['real_estate.tenant'].browse(docids)
        
        # Get maintenance costs for last 6 months
        six_months_ago = datetime.now() - timedelta(days=180)
        maintenance_costs = {}
        
        for t in tenants:
            costs = self.env['maintenance.request'].search([
                ('tenant_id', '=', t.id),
                ('completion_date', '>=', six_months_ago)
            ])
            maintenance_costs[t.id] = sum(costs.mapped('actual_cost'))
        
        return {
            'doc_ids': docids,
            'doc_model': 'real_estate.tenant',
            'docs': tenants,
            'maintenance_costs': maintenance_costs,
            'report_date': datetime.now(),
        }
        