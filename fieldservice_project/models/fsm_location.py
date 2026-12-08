# Copyright (C) 2019 - TODAY, Patrick Wilson
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class FSMLocation(models.Model):
    _inherit = "fsm.location"

    project_count = fields.Integer(
        compute="_compute_project_count", string="# Projects"
    )

    def _compute_project_count(self):
        for location in self:
            # _origin: an unsaved record (a form being filled in) has a NewId,
            # which a domain cannot use (20.0 logs a warning); it has none yet
            location_id = location._origin.id
            location.project_count = location_id and self.env[
                "project.project"
            ].search_count([("fsm_location_id", "=", location_id)])

    def action_view_project(self):
        for location in self:
            project_ids = self.env["project.project"].search(
                [("fsm_location_id", "=", location.id)]
            )
            # _for_xml_id, not env.ref().read(): reading ir.actions.act_window
            # is admin-only on 20.0, so the button raised AccessError for
            # every other user
            action = self.env["ir.actions.act_window"]._for_xml_id(
                "fieldservice_project.action_fsm_location_project"
            )
            action["context"] = {}
            if len(project_ids) == 1:
                action["views"] = [(self.env.ref("project.edit_project").id, "form")]
                action["res_id"] = project_ids.ids[0]
            else:
                action["domain"] = [("id", "in", project_ids.ids)]
            return action
