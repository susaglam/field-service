# Copyright (C) 2018, Open Source Integrators
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class FSMPerson(models.Model):
    _inherit = "fsm.person"

    skill_ids = fields.One2many(
        "fsm.person.skill",
        "person_id",
        string="Skills",
        help="Skills this worker has, each with a type and level, e.g. Tiling at "
        "level Expert. Orders that require skills only offer workers who have all of "
        "them, and the Worker Skills report summarises them per worker.",
    )
