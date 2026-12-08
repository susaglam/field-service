# Copyright (C) 2020 Brian McMaster <brian@mcmpest.com>
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
from odoo import api, fields, models
from odoo.exceptions import ValidationError


class FSMSize(models.Model):
    _name = "fsm.size"
    _description = "Field Service Size"

    name = fields.Char(required=True)
    type_id = fields.Many2one(
        "fsm.order.type",
        string="Order Type",
        help="The order type this size applies to, e.g. Floor area for the type "
        "Tiling. Work orders can only pick sizes of their own type, and the size "
        "marked Is the Order Size is filled in automatically.",
    )
    parent_id = fields.Many2one(
        "fsm.size",
        string="Parent Size",
        index=True,
        help="Optional broader size this one belongs under, to keep a long list of "
        "sizes organised, e.g. Wall tiles under Bathroom. For structure only: no "
        "calculation uses it.",
    )
    uom_id = fields.Many2one(
        "uom.uom",
        string="Unit of Measure",
        help="Unit the size is measured in, e.g. m² for an area or Units for a count. "
        "It is shown next to the quantity on the location and preset as the unit of "
        "the Order Size on work orders.",
    )
    is_order_size = fields.Boolean(
        string="Is the Order Size?", help="The default size for orders of this type"
    )

    _name_uniq = models.Constraint(
        "unique (name)",
        "Size name already exists!",
    )

    @api.constrains("is_order_size", "type_id")
    def _one_size_per_type(self):
        # per size: the old check read self as one record (Expected
        # singleton when several sizes were saved at once)
        for size in self.filtered("is_order_size"):
            others = self.search(
                [
                    ("type_id", "=", size.type_id.id),
                    ("is_order_size", "=", True),
                    ("id", "!=", size.id),
                ]
            )
            if others:
                raise ValidationError(
                    self.env._(
                        "Order type %(type)s already has an order size: %(size)s. "
                        "Untick 'Is the Order Size?' on one of them.",
                        type=size.type_id.display_name,
                        size=", ".join(others.mapped("name")),
                    )
                )
