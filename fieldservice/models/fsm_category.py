# Copyright (C) 2018 - TODAY, Open Source Integrators
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class FSMCategory(models.Model):
    _name = "fsm.category"
    _description = "Field Service Worker Category"

    name = fields.Char(required=True)
    parent_id = fields.Many2one(
        "fsm.category",
        string="Parent",
        help="Places this category under a broader one, so categories form a tree "
        "such as Sanitary/Plumbing. The category list then shows the full path. It "
        "only changes how the name is shown: workers and orders keep exactly the "
        "categories you pick.",
    )
    color = fields.Integer("Color Index", default=10)
    full_name = fields.Char(compute="_compute_full_name")
    description = fields.Char(
        help="Short explanation of what this category stands for, shown next to the "
        "name in the category list. Example: Fitters certified to connect gas "
        "appliances."
    )
    company_id = fields.Many2one(
        "res.company",
        string="Company",
        required=False,
        index=True,
        help="Company related to this category",
    )

    _name_uniq = models.Constraint(
        "unique (name)",
        "Category name already exists!",
    )

    def _compute_full_name(self):
        for record in self:
            record.full_name = (
                record.parent_id.full_name + "/" + record.name
                if record.parent_id
                else record.name
            )
