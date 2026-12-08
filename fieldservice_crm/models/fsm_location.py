# Copyright (C) 2019, Patrick Wilson
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class FSMLocation(models.Model):
    _inherit = "fsm.location"

    opportunity_count = fields.Integer(
        compute="_compute_opportunity_count", string="# Opportunities"
    )

    def _compute_opportunity_count(self):
        for fsm_location in self:
            # _origin: an unsaved record (a form being filled in) has a NewId,
            # which a domain cannot use (20.0 logs a warning); it has none yet
            location_id = fsm_location._origin.id
            fsm_location.opportunity_count = location_id and self.env[
                "crm.lead"
            ].search_count([("fsm_location_id", "=", location_id)])
