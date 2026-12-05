# Copyright (c) 2020 Pavlov Media <https://www.pavlovmedia.com>
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class ChangeLogType(models.Model):
    _name = "change.log.type"
    _order = "log_type_sequence"
    _description = "Change Log Type"

    name = fields.Char(string="Type", required=True)
    description = fields.Text(
        help="Explains which changes belong to this type, so everyone picks the same "
        "one. Example for Installation: new equipment placed, such as low-temperature "
        "radiators. Shown in the type configuration only."
    )
    log_type_sequence = fields.Integer(
        required=True,
        default=lambda self: self.env["ir.sequence"].next_by_code("res.log.impact")
        or 0,
        help="Position of this type in the Types list and in the Type dropdown of a "
        "change log; lower numbers come first. Change it by dragging the handle in "
        "the Types list.",
    )
