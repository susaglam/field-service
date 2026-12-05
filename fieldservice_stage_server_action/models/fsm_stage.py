# Copyright (C) 2019, Open Source Integrators
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class FSMStage(models.Model):
    _inherit = "fsm.stage"

    action_id = fields.Many2one(
        "ir.actions.server",
        string="Server Action",
        help="Server action that runs automatically each time an order enters this "
        "stage, or is created in it, with that order as the record. Example: an "
        "action that emails the customer when the order reaches Completed. Only order "
        "stages trigger it; leave empty for no automation.",
    )
