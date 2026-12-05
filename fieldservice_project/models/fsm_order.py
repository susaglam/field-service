# Copyright (C) 2019 - TODAY, Patrick Wilson
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import api, fields, models


class FSMOrder(models.Model):
    _inherit = "fsm.order"

    project_id = fields.Many2one(
        "project.project",
        string="Project",
        tracking=True,
        help="Project this order belongs to; the order then shows on the project's "
        "Service Orders tab. Filled with the team's project when you pick a team, and "
        "when the order is created from a project or task. If timesheets are used, "
        "the Timesheets tab only appears when a project is set.",
    )
    project_task_id = fields.Many2one(
        "project.task",
        string="Project Task",
        tracking=True,
        help="Project task this order carries out, e.g. the task Install shower in a "
        "bathroom renovation project. Set when the order is created from the task, "
        "and the order then shows on the task's Service Orders tab. Timesheet lines "
        "added on the order default to this task.",
    )

    def action_view_order(self):
        """
        This function returns an action that displays a full FSM Order
        form when viewing an FSM Order from a project.
        """
        action = self.env["ir.actions.actions"]._for_xml_id(
            "fieldservice.action_fsm_operation_order"
        )
        order = self.env["fsm.order"].search([("id", "=", self.id)])
        action["views"] = [(self.env.ref("fieldservice.fsm_order_form").id, "form")]
        action["res_id"] = order.id
        return action

    @api.onchange("team_id")
    def onchange_team_id(self):
        if self.team_id.project_id:
            self.project_id = self.team_id.project_id
