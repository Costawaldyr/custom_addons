from odoo import fields, models


class ResPartner(models.Model):
    # Pas de _name : on ne crée pas de modèle, on MODIFIE res.partner.
    # Odoo ajoute nos champs à la classe existante et nos colonnes à la table res_partner.
    _inherit = 'res.partner'

    is_instructor = fields.Boolean(string='Professeur', default=False)

    # Le même Many2many que attendee_ids sur la session, vu depuis le contact.
    # On réutilise la table de jonction déclarée dans session.py.
    session_ids = fields.Many2many(
        'openacademy.session',
        relation='openacademy_session_partner_rel',
        column1='partner_id',
        column2='session_id',
        string='Sessions suivies',
    )