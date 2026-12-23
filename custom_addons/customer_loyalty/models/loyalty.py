from odoo import models, fields


class CustomerLoyalty(models.Model):
    _name = 'customer.loyalty'
    _description = 'Customer Loyalty'

    name = fields.Char(
        string='Loyalty Program',
        required=True
    )

    active = fields.Boolean(
        string='Active',
        default=True
    )