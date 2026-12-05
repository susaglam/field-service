# Copyright (C) 2020 Brian McMaster <brian@mcmpest.com>
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
from odoo import fields, models


class FSMLocationSize(models.Model):
    _name = "fsm.location.size"
    _description = "Size for FSM Location"

    size_id = fields.Many2one(
        "fsm.size",
        required=True,
        index=True,
        help="Which size this line measures, chosen from Configuration, Sizes; its "
        "unit and order type come from that size. Each size can appear only once per "
        "location.",
    )
    type_id = fields.Many2one("fsm.order.type", index=True, related="size_id.type_id")
    quantity = fields.Float(
        required=True,
        help="The measured value at this location, in the size's unit, e.g. 6.5 for a "
        "floor area in m². Work orders at this location that use this size take it as "
        "their Order Size.",
    )
    uom_id = fields.Many2one("uom.uom", index=True, related="size_id.uom_id")
    location_id = fields.Many2one(
        "fsm.location",
        string="Location",
        required=True,
        index=True,
        help="Technical: the location whose Sizes tab holds this measurement.",
    )

    _one_size_per_location = models.Constraint(
        "unique(location_id, size_id)",
        "Only one size of same type allowed per location",
    )
