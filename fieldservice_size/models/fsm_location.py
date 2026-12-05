# Copyright (C) 2020 Brian McMaster <brian@mcmpest.com>
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
from odoo import fields, models


class FSMLocation(models.Model):
    _inherit = "fsm.location"

    location_size_ids = fields.One2many(
        "fsm.location.size",
        "location_id",
        string="Location Sizes",
        help="Measurements of this location, one line per size, e.g. Bathroom floor "
        "area 6.5 m² or Radiators 4. A work order at this location copies the "
        "quantity of the size set on the order (by default its order type's size) "
        "into Order Size.",
    )
