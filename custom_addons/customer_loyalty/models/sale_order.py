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
        # Vérifier la devise de l'entreprise
        for order in self:
            if order.company_id.currency_id.name != 'TND':
                raise UserError(
                    "La devise de l'entreprise doit être TND "
                    "pour appliquer la règle de fidélité."
                )

        result = super().action_confirm()

        for order in self:

            # Éviter une double attribution
            if order.loyalty_points_processed:
                continue

            partner = order.partner_id.commercial_partner_id
            company = order.company_id

            # Convertir le montant en TND si nécessaire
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

            # 1 point pour chaque tranche complète de 10 DT
            points = math.floor(amount_tnd / 10)

            account = False

            if points > 0:

                # Chercher le compte, même s'il est désactivé
                account = self.env['customer.loyalty'].with_context(
                    active_test=False
                ).search(
                    [('partner_id', '=', partner.id)],
                    limit=1
                )

                # Réactiver le compte s'il existe
                if account and not account.active:
                    account.write({'active': True})

                # Créer un compte uniquement s'il n'existe pas
                if not account:
                    account = self.env['customer.loyalty'].create({
                        'name': 'Loyalty - ' + partner.name,
                        'partner_id': partner.id,
                    })

                # Ajouter les points et enregistrer la transaction
                account.add_points(
                    points,
                    'Points earned from order ' + order.name
                )

            # Marquer la commande comme traitée
            order.write({
                'loyalty_points_processed': True,
                'loyalty_points_awarded': points,
                'loyalty_account_id': account.id if account else False,
            })

        return result

    def action_cancel(self):
        result = super().action_cancel()

        for order in self:
            if order.loyalty_points_processed:
                if order.loyalty_points_awarded > 0 and order.loyalty_account_id:
                    order.loyalty_account_id.reverse_points(
                        order.loyalty_points_awarded,
                        'Points reversed from cancelled order ' + order.name
                    )

                order.write({
                    'loyalty_points_processed': False,
                    'loyalty_points_awarded': 0,
                })

        return result