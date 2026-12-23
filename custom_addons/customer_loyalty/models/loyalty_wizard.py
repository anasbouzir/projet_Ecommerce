from odoo import models, fields
from odoo.exceptions import ValidationError


class CustomerLoyaltyPointsWizard(models.TransientModel):
    _name = 'customer.loyalty.points.wizard'
    _description = 'Loyalty Points Wizard'

    account_id = fields.Many2one(
        'customer.loyalty',
        string='Loyalty Account',
        required=True
    )

    operation = fields.Selection(
        [
            ('earned', 'Add Points'),
            ('redeemed', 'Redeem Points'),
        ],
        required=True
    )

    points = fields.Integer(
        string='Points',
        required=True
    )

    description = fields.Char(string='Description')

    def action_confirm(self):
        self.ensure_one()

        if self.points <= 0:
            raise ValidationError("Points must be greater than zero.")

        if self.operation == 'earned':
            self.account_id.add_points(
                self.points,
                self.description or 'Points earned'
            )
        else:
            self.account_id.redeem_points(
                self.points,
                self.description or 'Points redeemed'
            )

        return {'type': 'ir.actions.act_window_close'}