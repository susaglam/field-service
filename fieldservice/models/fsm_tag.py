# Copyright (C) 2018 - TODAY, Open Source Integrators
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class FSMTag(models.Model):
    _name = "fsm.tag"
    _description = "Field Service Tag"

    name = fields.Char(
        required=True,
        help="Tag label.",
    )
    parent_id = fields.Many2one(
        "fsm.tag",
        string="Parent",
        help="Puts this tag under a broader tag, for example Warranty/Leak. The tag "
        "list then shows the parent name before the tag name. It only changes how the "
        "tag is listed; orders keep exactly the tags you pick.",
    )
    color = fields.Integer(
        "Color Index",
        default=10,
        help="Kanban color index (1–11) for visual grouping.",
    )
    full_name = fields.Char(compute="_compute_full_name")
    company_id = fields.Many2one(
        "res.company",
        string="Company",
        required=True,
        index=True,
        default=lambda self: self.env.user.company_id,
        help="Company related to this tag",
    )

    _name_uniq = models.Constraint(
        "unique (name)",
        "Tag name already exists!",
    )

    def _compute_full_name(self):
        for record in self:
            record.full_name = (
                record.parent_id.name + "/" + record.name
                if record.parent_id
                else record.name
            )
