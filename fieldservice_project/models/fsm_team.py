# Copyright (C) 2020, Open Source Integrators
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class FSMTeam(models.Model):
    _inherit = "fsm.team"

    project_id = fields.Many2one(
        "project.project",
        string="Project",
        help="Default project for this team's work: when you choose this team on a "
        "field service order, the order's Project is filled with it. Example: the "
        "Installation team books its orders on the project Installations 2026.",
    )
