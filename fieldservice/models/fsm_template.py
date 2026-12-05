# Copyright (C) 2018 - TODAY, Open Source Integrators
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class FSMTemplate(models.Model):
    _name = "fsm.template"
    _description = "Field Service Order Template"

    name = fields.Char(required=True)
    instructions = fields.Html(
        help="Standard instructions for the worker. Choosing this template on a work "
        "order copies them into the order's Instructions tab, for example: bring the "
        "laser level, check the wall for pipes before drilling. Later edits here do "
        "not change existing orders."
    )
    category_ids = fields.Many2many(
        "fsm.category",
        string="Categories",
        help="Worker categories this kind of job needs. Choosing the template on a "
        "work order replaces the order's Categories with these, for example a Shower "
        "installation template with Tiler and Plumber.",
    )
    duration = fields.Float(help="Default duration in hours")
    company_id = fields.Many2one(
        "res.company",
        string="Company",
        index=True,
        help="Company related to this template",
    )
    type_id = fields.Many2one(
        "fsm.order.type",
        string="Type",
        help="Order type set on a work order when this template is chosen, for "
        "example Installation or Repair. Leave it empty to keep the type already on "
        "the order.",
    )
    team_id = fields.Many2one(
        "fsm.team",
        string="Team",
        help="Choose a team to be set on orders of this template",
    )
