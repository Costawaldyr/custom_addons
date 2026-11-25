# fields : les types de champs · models : la classe de base des modèles
from odoo import fields, models


class Course(models.Model):
    # Le nom technique : c'est lui qu'on utilise partout (relations, CSV, XML, self.env[...])
    _name = 'openacademy.course'

    # Liste de tuples : (nom de la contrainte, définition SQL, message d'erreur)
    # Odoo crée en base : ALTER TABLE openacademy_course ADD CONSTRAINT
    #                     openacademy_course_name_unique UNIQUE(name)
    _sql_constraints = [
        ('name_unique', 'UNIQUE(name)', "Un cours avec ce titre existe déjà."),
    ]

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

    def copy(self, default=None):
        # default peut être None : on en fait un dictionnaire (copie, pour ne pas
        # modifier le dictionnaire de l'appelant).
        default = dict(default or {})

        # Si l'appelant a déjà imposé un nom, on le respecte.
        if 'name' not in default:
            base_name = f"Copie de {self.name}"

            # --- Version de base : ---
            # default['name'] = base_name

            # --- Bonus : numéroter si le nom existe déjà ---
            # =like : comme LIKE en SQL, sensible à la casse, sans ajouter de % automatiquement.
            # On compte les cours qui s'appellent "Copie de X" ou "Copie de X (n)".
            count = self.search_count([('name', '=like', f"{base_name}%")])
            default['name'] = base_name if count == 0 else f"{base_name} ({count + 1})"

        # super() fait la vraie copie, avec nos valeurs par défaut
        return super().copy(default)