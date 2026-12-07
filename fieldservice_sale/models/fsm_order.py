# Copyright (C) 2019 Brian McMaster
# Copyright (C) 2019 Open Source Integrators
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
from odoo import fields, models


class FSMOrder(models.Model):
    _inherit = "fsm.order"

    # copy=False: a duplicated order is new work, not the order the sale
    # created; carrying the link would let the copy update the sale line too
    sale_id = fields.Many2one(
        "sale.order",
        copy=False,
        help="Sales order this field service order was created from, set when the "
        "sale is confirmed with a product that creates field service orders. Used to "
        "show the order on the sale and to link it to the invoice lines when the sale "
        "is invoiced.",
    )
    sale_line_id = fields.Many2one(
        "sale.order.line",
        copy=False,
        help="Sales order line this order was created for, when the product creates "
        "one order per sale order line; empty for an order made once per sale. When "
        "this order reaches Completed, the line's delivered quantity is set to the "
        "ordered quantity.",
    )

    def action_view_sales(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "res_model": "sale.order",
            "views": [[False, "form"]],
            "res_id": self.sale_line_id.order_id.id or self.sale_id.id,
            "context": {"create": False},
            "name": self.env._("Sales Orders"),
        }
