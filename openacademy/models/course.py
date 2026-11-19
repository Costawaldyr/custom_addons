# fields : les types de champs · models : la classe de base des modèles
from odoo import fields, models


class Course(models.Model):
    # Le nom technique : c'est lui qu'on utilise partout (relations, CSV, XML, self.env[...])
    _name = 'openacademy.course'
    # Le libellé lisible : affiché dans les messages d'erreur, les journaux, l'interface technique
    _description = 'Cours'

    # required=True : obligatoire dans l'interface ET contrainte NOT NULL en base
    name = fields.Char(string='Titre', required=True)

    # Text et non Char : une description peut faire plusieurs paragraphes.
    # Char est fait pour une ligne (nom, référence) ; Text n'a pas de limite pratique.
    description = fields.Text()

    # Selection : une liste fermée de valeurs.
    # (clé stockée en base, libellé affiché). On stocke 'basic', pas 'Basique' :
    # si on traduit ou renomme le libellé, les données restent valides.
    level = fields.Selection(
        selection=[
            ('basic', 'Basique'),
            ('medium', 'Moyen'),
            ('advanced', 'Avancé'),
        ],
        string='Niveau',
        default='basic',
    )

    # Many2one vers res.users : un cours a UN responsable,
    # un utilisateur peut être responsable de PLUSIEURS cours.
    # → colonne responsible_id (clé étrangère vers res_users.id)
    # ondelete='set null' : si l'utilisateur est supprimé, le champ est vidé
    # (le cours n'est pas supprimé). C'est la valeur par défaut, écrite ici pour être explicite.
    responsible_id = fields.Many2one(
        'res.users',
        string='Responsable',
        ondelete='set null',
        default=lambda self: self.env.user,   # bonus : l'utilisateur connecté par défaut
    )

    # One2many : "les sessions dont le course_id est ce cours".
    # 1er argument : le modèle cible
    # 2e argument : le nom du Many2one DANS le modèle cible qui pointe vers nous
    # → aucune colonne en base : Odoo fait un SELECT ... WHERE course_id = <id>
    session_ids = fields.One2many('openacademy.session', 'course_id', string='Sessions')