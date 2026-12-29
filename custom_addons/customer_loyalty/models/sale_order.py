import math

from odoo import models, fields
from odoo.exceptions import UserError


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    loyalty_points_processed = fields.Boolean(
        string='Loyalty Points Processed',
        default=False,
        copy=False,
        readonly=True
    )

    loyalty_points_reversed = fields.Boolean(
    string='Loyalty Points Reversed',
    default=False,
    copy=False,
    readonly=True
    )

    loyalty_points_awarded = fields.Integer(
        string='Loyalty Points Awarded',
        default=0,
        copy=False,
        readonly=True
    )

    loyalty_account_id = fields.Many2one(
        'customer.loyalty',
        string='Loyalty Account',
        copy=False,
        readonly=True
    )

    def action_confirm(self):
        for order in self:
            if order.company_id.currency_id.name != 'TND':
                raise UserError(
                    "La devise de l'entreprise doit être TND "
                    "pour appliquer la règle de fidélité."
                )

        result = super().action_confirm()

        for order in self:
            if order.loyalty_points_processed:
                continue

            partner = order.partner_id.commercial_partner_id
            company = order.company_id

            order_date = (
                order.date_order.date()
                if order.date_order
                else fields.Date.context_today(order)
            )

            amount_tnd = order.currency_id._convert(
                order.amount_total,
                company.currency_id,
                company,
                order_date
            )

            points = math.floor(amount_tnd / 10)
            account = False
            awarded_points = 0

            if points > 0:
                account = self.env['customer.loyalty'].with_context(
                    active_test=False
                ).search(
                    [('partner_id', '=', partner.id)],
                    limit=1
                )

                if account:
                    # Ne pas attribuer de points à un compte inactif.
                    if account.active:
                        account.add_points(
                            points,
                            'Points earned from order ' + order.name
                        )
                        awarded_points = points

                else:
                    account = self.env['customer.loyalty'].create({
                        'name': 'Loyalty - ' + partner.name,
                        'partner_id': partner.id,
                    })

                    account.add_points(
                        points,
                        'Points earned from order ' + order.name
                    )
                    awarded_points = points

            order.write({
                'loyalty_points_processed': True,
                'loyalty_points_awarded': awarded_points,
                'loyalty_account_id': account.id if account else False,
            })

        return result

    def action_cancel(self):
        result = super().action_cancel()

        for order in self:
            if (
                order.loyalty_points_processed
                and not order.loyalty_points_reversed
            ):
                if (
                    order.loyalty_points_awarded > 0
                    and order.loyalty_account_id
                ):
                    order.loyalty_account_id.reverse_points(
                        order.loyalty_points_awarded,
                        'Points reversed from cancelled order ' + order.name
                    )

                order.write({
                    'loyalty_points_reversed': True,
                })

        return result