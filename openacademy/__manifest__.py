# -*- coding: utf-8 -*-
{
    'name': "openacademy",
    'summary': "Gestion des cours et des sessions de formation",

    'description': """
        Long description of module's purpose
    """,

    'author': "Costa Waldyr",
    'website': "https://www.yourcompany.com",
    'license': 'LGPL-3',
    'category': 'Education',
    'version': '18.0.1.0.0',

    # any module necessary for this one to work correctly
    'depends': ['base', 'contacts', 'mail'],

    # always loaded
    'data': [
        'security/ir.model.access.csv',
        'data/sequence.xml',          # données : avant ou après les vues, peu importe ici
        'views/session_views.xml',          # 2. vues et actions
        'views/course_views.xml', 
        'views/res_partner_views.xml',       
        'views/menus.xml',                 # 3. menus : ils référencent les actions → en dernier
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo/demo.xml',
    ],

    'application': True ,
}

