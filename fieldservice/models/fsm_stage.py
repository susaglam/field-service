# Copyright (C) 2018 - TODAY, Open Source Integrators
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

import re

from odoo import api, fields, models
from odoo.exceptions import ValidationError

AVAILABLE_PRIORITIES = [("0", "Normal"), ("1", "Low"), ("2", "High"), ("3", "Urgent")]


class FSMStage(models.Model):
    _name = "fsm.stage"
    _description = "Field Service Stage"
    _order = "sequence, name, id"

    def _default_team_ids(self):
        default_team_id = self.env.context.get("default_team_id")
        return [default_team_id] if default_team_id else None

    active = fields.Boolean(default=True)
    name = fields.Char(
        required=True,
        translate=True,
        help="Display name of the stage (e.g. 'En Route', 'Completed').",
    )
    sequence = fields.Integer(default=1, help="Used to order stages. Lower is better.")
    legend_priority = fields.Text(
        "Priority Management Explanation",
        translate=True,
        help="Explanation text to help users using"
        " the star and priority mechanism on"
        " stages or orders that are in this"
        " stage.",
    )
    fold = fields.Boolean(
        "Folded in Kanban",
        help="This stage is folded in the kanban view when "
        "there are no record in that stage to display.",
    )
    is_closed = fields.Boolean(
        "Is a close stage", help="Services in this stage are considered as closed."
    )
    is_default = fields.Boolean("Is a default stage", help="Used a default stage")
    custom_color = fields.Char(
        "Color Code", default="#FFFFFF", help="Use Hex Code only Ex:-#FFFFFF"
    )
    description = fields.Text(
        translate=True,
        help="Explains what this stage means, shown as a tooltip on the stage column "
        "header in the work order kanban. Example: materials ordered, waiting for "
        "delivery before the fitter is scheduled.",
    )
    stage_type = fields.Selection(
        [
            ("order", "Order"),
            ("equipment", "Equipment"),
            ("location", "Location"),
            ("worker", "Worker"),
        ],
        "Type",
        help="The kind of record this stage is for: orders, equipment, locations or "
        "workers; Field Service Route adds day routes. Each kind has its own row of "
        "stages.",
        required=True,
        default="order",
    )
    require_signature = fields.Boolean(
        help="Whether to ask for a Customer Signature when the order is in this stage.",
    )
    company_id = fields.Many2one(
        "res.company",
        string="Company",
        default=lambda self: self.env.user.company_id.id,
        help="Company that uses this stage. Leave it empty to share the stage with "
        "all companies; users only see stages of their own companies and stages "
        "without a company. New work orders only start in a default stage of the "
        "current company or one without company.",
    )
    team_ids = fields.Many2many(
        "fsm.team",
        "order_team_stage_rel",
        "stage_id",
        "team_id",
        string="Teams",
        default=lambda self: self._default_team_ids(),
        help="Teams that use this work order stage. An order's stage bar offers only "
        "stages of its own team plus stages without a team, and a team's order kanban "
        "shows these stages as columns. Leave empty to use the stage for every team.",
    )

    def get_color_information(self):
        # every stage needs its colour in the map; stages are a short config list
        stage_ids = self.search([])  # pylint: disable=no-search-all
        color_information_dict = []
        for stage in stage_ids:
            color_information_dict.append(
                {
                    "color": stage.custom_color,
                    "field": "stage_id",
                    "opt": "==",
                    "value": stage.name,
                }
            )
        return color_information_dict

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            # Ask for the clashing stage instead of loading every stage (W8163).
            # Both keys must be given, as the loop this replaces required.
            if (
                "stage_type" in vals
                and "sequence" in vals
                and self.search_count(
                    [
                        ("stage_type", "=", vals["stage_type"]),
                        ("sequence", "=", vals["sequence"]),
                    ],
                    limit=1,
                )
            ):
                raise ValidationError(
                    self.env._(
                        "Cannot create FSM Stage because "
                        "it has the same Type and Sequence "
                        "of an existing FSM Stage."
                    )
                )
        return super().create(vals_list)

    @api.constrains("custom_color")
    def _check_custom_color_hex_code(self):
        # Per stage, and an empty colour is allowed: the old check ran
        # len(False) when the colour was cleared (TypeError) and read self as
        # one record.
        for stage in self:
            color = stage.custom_color
            if color and not re.fullmatch(r"#[0-9A-Fa-f]{6}", color):
                raise ValidationError(
                    self.env._(
                        "%(color)s is not a colour code. Use # and six hexadecimal "
                        "digits, e.g. #FF8800 for orange.",
                        color=color,
                    )
                )
