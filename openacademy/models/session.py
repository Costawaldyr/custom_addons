from odoo import fields, models


class Session(models.Model):
    _name = 'openacademy.session'
    _description = 'Session de formation'

    name = fields.Char(required=True)

    # Date et non Datetime : une session commence un jour, l'heure n'a pas d'importance ici.
    # default=fields.Date.today : on passe la FONCTION (sans parenthèses),
    # Odoo l'appelle à chaque création. Avec des parenthèses, la date serait
    # figée au jour du démarrage du serveur.
    start_date = fields.Date(string='Date de début', default=fields.Date.today)
    end_date = fields.Date(string='Date de fin')

    # Float : une durée peut être d'une demi-journée (0.5).
    # digits=(6, 1) : 6 chiffres au total, dont 1 après la virgule.
    duration = fields.Float(string='Durée (jours)', digits=(6, 1))

    # Le pendant du One2many du cours. C'est LUI qui crée la colonne course_id.
    # ondelete='cascade' : si on supprime le cours, ses sessions sont supprimées.
    # Une session sans cours n'a pas de sens.
    course_id = fields.Many2one(
        'openacademy.course', string='Cours', required=True, ondelete='cascade',
    )

    # Un professeur par session ; un professeur donne plusieurs sessions.
    instructor_id = fields.Many2one('openacademy.contact', string='Professeur')

    # Plusieurs participants par session, plusieurs sessions par participant.
    # On NOMME la table de jonction pour pouvoir déclarer le même lien
    # de l'autre côté (dans contact.py) avec la même table.
    attendee_ids = fields.Many2many(
        'openacademy.contact',
        relation='openacademy_session_contact_rel',
        column1='session_id',     # la colonne qui contient l'id de LA SESSION
        column2='contact_id',     # la colonne qui contient l'id DU CONTACT
        string='Participants',
    )

    # Le niveau est une propriété du COURS. Le recopier dans la session créerait
    # deux sources de vérité qui finiraient par diverger.
    # related : Odoo lit course_id.level à chaque affichage.
    level = fields.Selection(related='course_id.level', string='Niveau')

    state = fields.Selection(
        selection=[
            ('draft', 'Brouillon'),
            ('confirm', 'Confirmé'),
            ('done', 'Terminé'),
            ('cancel', 'Annulé'),
        ],
        string='État',
        default='draft',     # toute nouvelle session commence en brouillon
        required=True,
        readonly=True,       # impossible à modifier à la main : seuls les boutons changent l'état
        copy=False,          # une session dupliquée repart en brouillon
    )

    # Convention Odoo : les méthodes appelées par des boutons commencent par action_.
    # self est un RECORDSET : depuis la liste, l'utilisateur peut sélectionner
    # plusieurs sessions et appeler l'action sur toutes en même temps.

    def action_confirm(self):
        # write() sur le recordset entier : une seule requête SQL pour tous les enregistrements.
        # Équivalent à "for rec in self: rec.state = 'confirm'", en plus efficace.
        self.write({'state': 'confirm'})

    def action_done(self):
        self.write({'state': 'done'})

    def action_cancel(self):
        self.write({'state': 'cancel'})

    def action_set_draft(self):
        self.write({'state': 'draft'})