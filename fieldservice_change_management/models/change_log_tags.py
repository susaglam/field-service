# Copyright (c) 2020 Pavlov Media <https://www.pavlovmedia.com>
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class ChangeLogTags(models.Model):
    _name = "change.log.tag"
    _order = "name"
    _description = "Change Log Tags"

    name = fields.Char(required=True)
    description = fields.Text(
        help="Explains when to use this tag, so the team tags changes consistently. "
        "Example for Warranty: the change was done free of charge under warranty. "
        "Shown in the tag configuration only."
    )
    color = fields.Integer(string="Color Index")

    _name_uniq = models.Constraint(
        "unique (name)",
        "Tag name already exists!",
    )
