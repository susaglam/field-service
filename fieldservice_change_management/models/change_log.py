# Copyright (c) 2020 Pavlov Media <https://www.pavlovmedia.com>
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class ChangeLog(models.Model):
    _name = "change.log"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "implemented_on desc"
    _description = "Change Log"

    active = fields.Boolean(default=True)
    name = fields.Char(string="Title", required=True)
    location_id = fields.Many2one(
        "fsm.location",
        string="FSM Location",
        help="The service location where the change was made, e.g. the customer's "
        "house where the radiators were replaced. Required on the form. The "
        "location's Change Logs button and its Change Logs PDF list every entry "
        "linked here.",
    )
    implemented_on = fields.Datetime(
        required=True,
        default=fields.Datetime.now,
        help="When the change was actually carried out at the location; defaults to "
        "the moment you create the entry. The change history is sorted on this date, "
        "newest first, and the report prints it as Changed On.",
    )
    description = fields.Text(
        required=True,
        help="What was changed and why, in enough detail for the next technician at "
        "this location. Example: Replaced the leaking shower mixer cartridge in the "
        "upstairs bathroom. Required; printed in the Change Logs report.",
    )
    user_id = fields.Many2one(
        "res.users",
        string="Changed By",
        default=lambda self: self.env.user,
        tracking=True,
        required=True,
        help="The person who made the change or is responsible for it; defaults to "
        "you. Changes to this field are tracked in the chatter, and the My Change "
        "Logs filter shows the entries where you are set here.",
    )
    tag_ids = fields.Many2many(
        "change.log.tag",
        string="Tags",
        help="Free labels to group and find change logs, e.g. Plumbing, Electrical or "
        "Warranty. Only existing tags can be picked here; create them under Change "
        "Logs, Configuration, Tags.",
    )
    type_id = fields.Many2one(
        "change.log.type",
        string="Type",
        required=True,
        help="What kind of change this is, e.g. Installation, Configuration or "
        "Repair. Required. Types are kept under Change Logs, Configuration, Types, "
        "and the type is printed in the Change Logs report.",
    )
    impact_id = fields.Many2one(
        "change.log.impact",
        string="Impact",
        required=True,
        help="How much the change affects the location or the customer, e.g. Low, "
        "Medium or High (shipped as examples). Required. Use it to group or filter "
        "the change history; levels are kept under Change Logs, Configuration, "
        "Impacts.",
    )
    stage_id = fields.Many2one(
        "change.log.stage",
        string="Stage",
        group_expand="_read_group_stage_ids",
        default=lambda self: self.env.ref(
            "fieldservice_change_management.change_log_stage_active"
        )
        or 0,
        help="Select the current stage of the Bandwidth Change.",
    )
