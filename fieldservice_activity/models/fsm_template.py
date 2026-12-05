# Copyright (C) 2019, Open Source Integrators
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class FSMTemplate(models.Model):
    _inherit = "fsm.template"

    temp_activity_ids = fields.One2many(
        "fsm.activity",
        "fsm_template_id",
        "Activities",
        help="Checklist of steps for every work order made from this template, e.g. "
        "measure the room, check the water pressure, photograph the old installation. "
        "Choosing the template on an order copies these steps to its Activities tab "
        "and replaces the ones already there.",
    )
