from odoo import fields, models, api


class Session(models.Model):
    _name = 'openacademy.session'

    _sql_constraints = [
        ('name_unique', 'UNIQUE(name)', "Une session avec ce nom existe déjà."),
    ]

    _description = 'Session de formation'

    # _name ET _inherit : on garde NOTRE modèle (openacademy.session),
    # et on y ajoute le comportement des deux mixins.
    # mail.thread         : messages, abonnés, suivi des modifications
    # mail.activity.mixin : activités planifiées (appel, réunion, à faire…)
    _inherit = ['mail.thread', 'mail.activity.mixin']
   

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

    # Le professeur est maintenant un res.partner.
    # domain : seuls les contacts cochés "professeur" sont proposés dans la liste déroulante.
    # C'est un filtre d'INTERFACE : il ne valide pas les données écrites par du code.
    instructor_id = fields.Many2one(
        'res.partner',
        string='Professeur',
        domain=[('is_instructor', '=', True)],
    )

    attendee_ids = fields.Many2many(
        'res.partner',
        relation='openacademy_session_partner_rel',   # nouveau nom de table : nouveau modèle cible
        column1='session_id',
        column2='partner_id',
        string='Participants',
    )

    # Le niveau est une propriété du COURS. Le recopier dans la session créerait
    # deux sources de vérité qui finiraient par diverger.
    # related : Odoo lit course_id.level à chaque affichage.
    level = fields.Selection(related='course_id.level', string='Niveau')

     # tracking=True : chaque modification de ce champ est notée dans le chatter
    # ("État : Brouillon → Confirmé"), avec l'auteur et la date.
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
        copy=False, 
        tracking=True,         # une session dupliquée repart en brouillon
    )

    reference = fields.Char(
        string='Référence',
        readonly=True,       # attribuée par le système, jamais saisie
        copy=False,          # une copie ne reprend pas la référence de l'original
        default='Nouveau',   # valeur affichée tant que la session n'est pas enregistrée
        index=True,          # on recherche souvent par référence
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
    

    # @api.constrains : la méthode est appelée après chaque create/write
    # qui touche start_date OU end_date.
    @api.constrains('start_date', 'end_date')
    def _check_dates(self):
        for session in self:
            # On ne compare que si les deux dates sont remplies :
            # une date vide (False) ne peut pas être comparée à une date.
            if session.start_date and session.end_date \
                    and session.end_date < session.start_date:
                # ValidationError : annule l'enregistrement et affiche le message
                raise ValidationError(
                    f"La session « {session.name} » se termine avant de commencer."
                )

    # Bonus : pas deux sessions du même cours le même jour
    @api.constrains('course_id', 'start_date')
    def _check_unique_course_date(self):
        for session in self:
            duplicate = self.search_count([
                ('id', '!=', session.id),                     # pas soi-même !
                ('course_id', '=', session.course_id.id),
                ('start_date', '=', session.start_date),
            ])
            if duplicate:
                raise ValidationError(
                    "Une session de ce cours commence déjà à cette date."
                )

    @api.model_create_multi
    def create(self, vals_list):
        # vals_list : une liste de dictionnaires (une création peut en faire plusieurs d'un coup)
        for vals in vals_list:
            # On n'écrase pas une référence fournie explicitement (import, autre module)
            if vals.get('reference', 'Nouveau') == 'Nouveau':
                # next_by_code : lit la séquence dont le code est 'openacademy.session',
                # renvoie le prochain numéro formaté ("SESS/2026/0007") et incrémente le compteur.
                vals['reference'] = self.env['ir.sequence'].next_by_code('openacademy.session')
        # super() fait la vraie création, avec les références ajoutées
        return super().create(vals_list)