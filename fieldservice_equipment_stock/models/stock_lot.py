# Copyright (C) 2018 - TODAY, Open Source Integrators
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class StockLot(models.Model):
    _inherit = "stock.lot"

    fsm_equipment_id = fields.Many2one(
        "fsm.equipment",
        string="Equipment",
        help="The Field Service equipment record for this serial number, e.g. the "
        "boiler installed at a customer's location. Set automatically when an "
        "equipment gets this serial or a transfer creates the equipment; read-only "
        "here.",
    )
