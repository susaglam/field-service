# Copyright (c) 2020 Pavlov Media <https://www.pavlovmedia.com>
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class ChangeLogImpact(models.Model):
    _name = "change.log.impact"
    _order = "log_impact_sequence"
    _description = "Change Log Impact"

    name = fields.Char(string="Impact", required=True)
    description = fields.Text(
        help="Explains when to choose this impact level, so everyone rates changes "
        "the same way. Example for High: the customer cannot use the bathroom while "
        "the work is done. Not shown on the change log itself."
    )
    log_impact_sequence = fields.Integer(
        required=True,
        default=lambda self: self.env["ir.sequence"].next_by_code("res.log.impact")
        or 0,
        help="Position of this impact level in the Impacts list and in the Impact "
        "dropdown of a change log; lower numbers come first. Change it by dragging "
        "the handle in the Impacts list.",
    )
