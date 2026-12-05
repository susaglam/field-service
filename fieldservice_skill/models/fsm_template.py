# Copyright (C) 2018, Open Source Integrators
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class FSMTemplate(models.Model):
    _inherit = "fsm.template"

    skill_ids = fields.Many2many(
        "hr.skill",
        string="Required Skills",
        help="Skills a worker needs for orders made from this template. Choosing the "
        "template on an order copies them into its Required Skills, so Assigned To "
        "only offers qualified workers. Example: the template Boiler service requires "
        "Gas certificate.",
    )
