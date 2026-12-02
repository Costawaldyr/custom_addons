from odoo import api, fields, models


class BiblioRoom(models.Model):
    _name = 'biblio.room'
    _description = 'Salle de travail'
    _order = 'name'

    name = fields.Char('Salle', required=True)
    seats = fields.Integer('Places')
    daily_price = fields.Float('Prix par jour', required=True)
    booking_ids = fields.One2many('biblio.room.booking', 'room_id', string='Réservations')

    # TODO le nombre de réservations de la salle (champ calculé), pour le bouton intelligent

    booking_count = fields.Integer('Nombre de réservations', compute='_compute_booking_count')

  
    @api.depends('booking_ids')
    def _compute_booking_count(self):
        for room in self:
            room.booking_count = len(room.booking_ids)
    
    #Action du bouton intelligent est un bouton avec un compteur
    def action_view_bookings(self):
        self.ensure_one() # vérifie qu'on travaille sur une seule salle.
        return {
            'type': 'ir.actions.act_window',
            'name': 'Réservations',
            'res_model': 'biblio.room.booking',
            'view_mode': 'list,form',
            'domain': [('room_id', '=', self.id)],
            'context': {'default_room_id': self.id},
        }


class BiblioRoomBooking(models.Model):
    _name = 'biblio.room.booking'
    _description = "Réservation d'une salle"
    _order = 'start_date desc'

    room_id = fields.Many2one('biblio.room', string='Salle', required=True)
    customer = fields.Char('Réservé par', required=True)
    start_date = fields.Date('Début', required=True, default=fields.Date.context_today)
    end_date = fields.Date('Fin', required=True)
    deposit = fields.Float('Caution')

    # TODO daily_price (lié à la salle), duration (calculé) et total_price (calculé et stocké)

    daily_price = fields.Float('Prix par jour', related='room_id.daily_price')
    duration = fields.Integer('Durée(jours)', compute= '_compute_duration')
    total_price = fields.Float('Prix Total', compute='_compute_total_price', store=True)

    """
        La durée dépend de deux champs :
        - start_date : date de début ;
        - end_date : date de fin.
        Si une de ces dates change, Odoo relance le calcul
    """
    @api.depends('start_date', 'end_date')
    def _compute_duration(self):
        for booking in self:
            if booking.start_date and booking.end_date:
                booking.duration = (booking.end_date - booking.start_date).days + 1
            else:
                booking.duration = 0


    @api.depends('start_date', 'end_date', 'room_id.daily_price')
    def _compute_total_price(self):
        for booking in self:
            booking.total_price = (booking.duration * booking.daily_price)


    # TODO le nom affiché : « Réservation <salle> – <date de début> »

    @api.depends('room_id.name','start_date')
    def _compute_display_name(self):
        for booking in self:
            if booking.room_id and booking.start_date:
                date = booking.start_date.strftime('%d/%m/%Y') #On utilise strftime('%d/%m/%Y') pour afficher la date dans le format demandé.
                booking.display_name = (f"Réservation {booking.room_id.name} – {date}" )
            else:
                booking.display_name = 'Nouvelle reservation'
                #Odoo utilise display_name pour afficher le nom d'un enregistrement dans plusieurs endroits, 
              


    # TODO la caution proposée quand on choisit la salle (onchange)

    """
        On utilise api.onchange  car cette méthode réagit pendant la saisie dans le formulaire, avant l'enregistrement.
        onchange ne fonctionne que dans le formulaire. 
        Une création par code Python, un import CSV ou un appel API ne déclenchera pas cette méthode.
    """
    @api.onchange('room_id')
    def _onchange_room(self):
        if self.room_id:
            self.deposit = self.room_id.daily_price * 2
