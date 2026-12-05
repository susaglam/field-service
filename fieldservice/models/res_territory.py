# Copyright (C) 2018 - TODAY, Open Source Integrators
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class ResTerritory(models.Model):
    _inherit = "res.territory"

    person_ids = fields.Many2many(
        "fsm.person",
        string="Field Service Workers",
        help="Field Service workers who cover this territory; the same link as the "
        "Territories tab on the worker. With Auto-populate Workers on Location based "
        "on Territory on, picking this territory on a location adds these workers to "
        "its Preferred Workers.",
    )
    person_id = fields.Many2one(
        "fsm.person",
        string="Primary Assignment",
        help="The main Field Service worker responsible for this territory. Every "
        "location in the territory shows this worker as Primary Assignment on its "
        "Territory tab; it does not assign orders by itself.",
    )
