{
    'name': 'Customer Loyalty',
    'version': '19.0.1.0.0',
    'summary': 'Customer loyalty and rewards management',
    'description': 'Manage customer loyalty points and rewards.',
    'category': 'Sales',
    'author': 'SmartShop AI Team',
    'license': 'LGPL-3',
    'depends': ['base', 'sale'],
    'data': [
    'security/ir.model.access.csv',
    'views/loyalty_views.xml',
    ],
    'installable': True,
    'application': True,
}