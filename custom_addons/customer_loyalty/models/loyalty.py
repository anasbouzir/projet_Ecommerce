
from odoo import models, fields, api
from odoo.exceptions import ValidationError


class CustomerLoyalty(models.Model):
    _name = 'customer.loyalty'
    _description = 'Customer Loyalty Account'

    name = fields.Char(
        string='Account Name',
        required=True
    )

    partner_id = fields.Many2one(
        'res.partner',
        string='Customer',
        required=True
    )

    points_balance = fields.Integer(
        string='Points Balance',
        default=0,
        readonly=True
    )

    points_debt = fields.Integer(
    string='Points Debt',
    default=0,
    readonly=True
    )

    active = fields.Boolean(
        string='Active',
        default=True
    )

    transaction_ids = fields.One2many(
        'customer.loyalty.transaction',
        'account_id',
        string='Transactions'
    )

    _unique_customer_loyalty = models.Constraint(
    'UNIQUE(partner_id)',
    'A customer can have only one loyalty account.'
)

    def add_points(self, points, description='Points earned'):
        for account in self:
            if points <= 0:
                raise ValidationError("Points must be positive.")

            debt_paid = min(points, account.points_debt)
            available_points = points - debt_paid

            account.write({
                'points_debt': account.points_debt - debt_paid,
                'points_balance': account.points_balance + available_points,
            })

            self.env['customer.loyalty.transaction'].create({
                'account_id': account.id,
                'transaction_type': 'earned',
                'points': points,
                'description': description,
            })

    def redeem_points(self, points, description='Points redeemed'):
        for account in self:
            if points <= 0:
                raise ValidationError("Points must be positive.")

            if points > account.points_balance:
                raise ValidationError("Insufficient loyalty points.")

            account.points_balance -= points

            self.env['customer.loyalty.transaction'].create({
                'account_id': account.id,
                'transaction_type': 'redeemed',
                'points': points,
                'description': description,
            })

    def reverse_points(self, points, description='Points reversed'):
        for account in self:
            if points <= 0:
                raise ValidationError("Points must be positive.")

            points_to_remove = min(points, account.points_balance)
            debt_to_add = points - points_to_remove

            account.write({
                'points_balance': account.points_balance - points_to_remove,
                'points_debt': account.points_debt + debt_to_add,
            })

            self.env['customer.loyalty.transaction'].create({
                'account_id': account.id,
                'transaction_type': 'reversed',
                'points': points,
                'description': description,
            })

    def action_open_add_points(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Add Loyalty Points',
            'res_model': 'customer.loyalty.points.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_account_id': self.id,
                'default_operation': 'earned',
            },
        }
    def action_open_redeem_points(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Redeem Loyalty Points',
            'res_model': 'customer.loyalty.points.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_account_id': self.id,
                'default_operation': 'redeemed',
            },
        }

class CustomerLoyaltyTransaction(models.Model):
    _name = 'customer.loyalty.transaction'
    _description = 'Loyalty Points Transaction'
    _order = 'date desc, id desc'

    account_id = fields.Many2one(
        'customer.loyalty',
        string='Loyalty Account',
        required=True,
        ondelete='cascade'
    )

    transaction_type = fields.Selection(
    [
        ('earned', 'Points Earned'),
        ('redeemed', 'Points Redeemed'),
        ('reversed', 'Points Reversed'),
    ],
    string='Transaction Type',
    required=True
    )

    points = fields.Integer(
        string='Points',
        required=True
    )

    description = fields.Char(string='Description')

    date = fields.Datetime(
        string='Date',
        default=fields.Datetime.now,
        required=True
    )
