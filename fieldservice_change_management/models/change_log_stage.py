# Copyright (c) 2020 Pavlov Media <https://www.pavlovmedia.com>
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class ChangeLogStage(models.Model):
    _name = "change.log.stage"
    _order = "stage_sequence"
    _description = "Change Log Stage"

    name = fields.Char(string="Stage", required=True)
    description = fields.Text(
        help="Explains what this stage means, so everyone moves change logs to it at "
        "the same point. Example: Active means the change is live at the location. "
        "Shown in the stage configuration only, not on the change log."
    )
    fold = fields.Boolean(
        string="Folded",
        help="Folded stages are not shown as a step in the status bar of a change log "
        "but in the dropdown at its end, unless the log is in that stage. Use it for "
        "stages you rarely pick, e.g. Cancelled.",
    )
    is_close = fields.Boolean(
        string="Closing Kanban Stage",
        help="Marks a stage that means the change is finished, for example "
        "Implemented. For your own filters and reports only: nothing in this module "
        "acts on it automatically.",
    )
    stage_sequence = fields.Integer(
        required=True,
        default=lambda self: self.env["ir.sequence"].next_by_code("res.log.impact")
        or 0,
        help="Position of this stage in the status bar of a change log and in the "
        "Stages list; lower numbers come first. Change it by dragging the handle in "
        "the Stages list.",
    )
