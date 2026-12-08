# Copyright 2026 Binhex
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
from odoo import models


class MailComposeMessage(models.TransientModel):
    _inherit = "mail.compose.message"

    def _action_send_mail(self, *args, **kwargs):
        """Once the confirmation request is actually sent, store on the order
        the token its link carries, which invalidates the previous link, and
        flag the order as 'requested'.

        Only the composer opened by Request Confirmation carries the token in
        its context. The 18.0 module used a composer model of its own for
        this; on 20.0 the standard composer's recipients and attachments are
        computed from the template, which that copy lost.
        """
        result = super()._action_send_mail(*args, **kwargs)
        token = self.env.context.get("appointment_access_token")
        if token:
            for wizard in self.filtered(lambda w: w.model == "fsm.order"):
                orders = self.env["fsm.order"].browse(wizard._evaluate_res_ids())
                orders._regenerate_appointment_token(token)
                orders._mark_appointment_requested()
        return result
