# Copyright (C) 2025, Brian McMaster
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class FSMStage(models.Model):
    _inherit = "fsm.stage"

    portal_visible = fields.Boolean(
        string="Visible in Portal",
        default=True,
        help="Show the orders in this stage to the customer on the portal. Turn it "
        "off for internal stages, for example a draft or planning stage, so the "
        "customer only sees the orders that concern them.",
    )
