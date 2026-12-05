# Copyright 2025 Camptocamp SA
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class RepairOrder(models.Model):
    _inherit = "repair.order"

    fsm_order_id = fields.Many2one(
        "fsm.order",
        string="Field Service Order",
        help="Technical: the work order that created this repair order. The Repair "
        "Orders button and list on the work order are based on it.",
    )
