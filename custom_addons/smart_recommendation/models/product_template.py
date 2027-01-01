from odoo import models


class ProductTemplate(models.Model):
    _inherit = 'product.template'

    def get_smart_recommendations(self, limit=4):
        self.ensure_one()
        Line = self.env['sale.order.line'].sudo()
        orders = Line.search([
            ('product_id.product_tmpl_id', '=', self.id),
            ('order_id.state', '=', 'sale'),
        ]).order_id

        groups = Line._read_group(
            [('order_id', 'in', orders.ids), ('product_id', '!=', False)],
            ['product_id'], ['__count'], order='__count desc')

        website = self.env['website'].get_current_website()
        visible = [
            ('id', '!=', self.id),
            ('sale_ok', '=', True),
            ('is_published', '=', True),
            ('website_id', 'in', [False, website.id]),
        ]

        result = self.browse()
        for product, _count in groups:
            result |= product.product_tmpl_id.filtered_domain(visible)

        if len(result) < limit:
            result |= self.search(visible + [
                ('public_categ_ids', 'in', self.public_categ_ids.ids),
            ], limit=limit)

        return result[:limit]