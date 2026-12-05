# Copyright (C) 2018 Brian McMaster
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class FSMTeam(models.Model):
    _name = "fsm.team"
    _description = "Field Service Team"
    _inherit = ["mail.thread", "mail.activity.mixin"]

    def _default_stages(self):
        return self.env["fsm.stage"].search([("is_default", "=", True)])

    def _compute_order_count(self):
        order_data = self.env["fsm.order"]._read_group(
            [("team_id", "in", self.ids), ("stage_id.is_closed", "=", False)],
            groupby=["team_id"],
            aggregates=["__count"],
        )
        result = {team.id: count for team, count in order_data}
        for team in self:
            team.order_count = result.get(team.id, 0)

    def _compute_order_need_assign_count(self):
        order_data = self.env["fsm.order"]._read_group(
            [
                ("team_id", "in", self.ids),
                ("person_id", "=", False),
                ("stage_id.is_closed", "=", False),
            ],
            groupby=["team_id"],
            aggregates=["__count"],
        )
        result = {team.id: count for team, count in order_data}
        for team in self:
            team.order_need_assign_count = result.get(team.id, 0)

    def _compute_order_need_schedule_count(self):
        order_data = self.env["fsm.order"]._read_group(
            [
                ("team_id", "in", self.ids),
                ("scheduled_date_start", "=", False),
                ("stage_id.is_closed", "=", False),
            ],
            groupby=["team_id"],
            aggregates=["__count"],
        )
        result = {team.id: count for team, count in order_data}
        for team in self:
            team.order_need_schedule_count = result.get(team.id, 0)

    name = fields.Char(
        required=True,
        translate=True,
        help="Name of the team (e.g. 'Plumbing Crew A').",
    )
    description = fields.Text(
        translate=True,
        help="Short explanation of what this team does, shown on the team form and in "
        "the team list. Example: tilers and plumbers for bathroom renovations in the "
        "north.",
    )
    active = fields.Boolean(default=True)
    color = fields.Integer("Color Index")
    stage_ids = fields.Many2many(
        "fsm.stage",
        "order_team_stage_rel",
        "team_id",
        "stage_id",
        string="Stages",
        default=lambda self: self._default_stages(),
        help="Work order stages this team uses; the same link as Teams on each stage. "
        "A new team gets every stage marked as a default stage. The stage bar of the "
        "team's orders offers these stages plus stages without a team.",
    )
    order_ids = fields.One2many(
        "fsm.order",
        "team_id",
        string="Orders",
        domain=[("stage_id.is_closed", "=", False)],
        help="Technical: the open work orders of this team, meaning orders in a stage "
        "that is not marked as closed. Not shown on screen; the team dashboard counts "
        "its orders separately.",
    )
    order_count = fields.Integer(compute="_compute_order_count", string="Orders Count")
    order_need_assign_count = fields.Integer(
        compute="_compute_order_need_assign_count", string="Orders to Assign"
    )
    order_need_schedule_count = fields.Integer(
        compute="_compute_order_need_schedule_count", string="Orders to Schedule"
    )
    sequence = fields.Integer(default=1, help="Used to sort teams. Lower is better.")
    company_id = fields.Many2one(
        "res.company",
        string="Company",
        required=True,
        index=True,
        default=lambda self: self.env.company,
        help="Company related to this team",
    )

    _name_uniq = models.Constraint(
        "unique (name)",
        "Team name already exists!",
    )
