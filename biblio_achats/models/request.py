from odoo import fields, models
from odoo.exceptions import AccessError

class BiblioPurchaseRequest(models.Model):
    _name = 'biblio.purchase.request'
    _description = "Demande d'achat de livre"
    _order = 'date desc, id desc'

    name = fields.Char('Livre demandé', required=True)
    reason = fields.Char('Pourquoi ce livre ?')
    price = fields.Float('Prix estimé')
    librarian_id = fields.Many2one('res.users', string='Bibliothécaire', default=lambda self: self.env.user)
    date = fields.Date('Date', default=fields.Date.context_today)
    state = fields.Selection([
        ('draft', 'Brouillon'),
        ('submitted', 'Envoyée'),
        # TODO l'état « À valider »
        ('review', 'À valider'),
        ('done', 'Commandée'),
    ], string='État', default='draft', required=True, readonly=True)
    notes = fields.Text('Notes')

    def action_submit(self):
        self.write({'state': 'submitted'})

    def action_request_validation(self):
        self.write({'state': 'review'})
    
    def action_done(self):
    # TODO « Commander » fait passer en « À valider » ; seul un responsable valide (passage en « Commandée »)
        if not self.env.user.has_group('biblio_achats.group_purchase_request_manager'):
            raise AccessError(
                "Seul un responsable peut valider une demande d'achat."
            )
        self.write({'state': 'done'})
