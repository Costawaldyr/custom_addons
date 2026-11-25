from odoo import fields, models


class Contact(models.Model):
    _name = 'openacademy.contact'
    _description = 'Contact (participant ou professeur)'

    name = fields.Char(required=True)

    # Image : un Binary spécialisé (redimensionnement, aperçu).
    # max_width / max_height : Odoo redimensionne l'image à l'enregistrement.
    image = fields.Image(string='Photo', max_width=512, max_height=512)

    birth_date = fields.Date(string='Date de naissance')
    email = fields.Char(string='Email')
    phone = fields.Char(string='Téléphone')
    website = fields.Char(string='Site web')

    # Informations complémentaires
    active = fields.Boolean(
        string='Actif',
        default=True
    )

    description = fields.Text(string='Description')
    notes = fields.Text(string='Notes internes')

     # Le même Many2many que attendee_ids, vu de l'autre côté :
    # même table, colonnes INVERSÉES (column1 = "moi" = le contact).
    session_ids = fields.Many2many(
        'openacademy.session',
        relation='openacademy_session_contact_rel',
        column1='contact_id',
        column2='session_id',
        string='Sessions suivies',
    )