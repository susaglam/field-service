# Copyright 2019 Akretion <raphael.reverdy@akretion.com>
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class AccountMoveLine(models.Model):
    _inherit = "account.move.line"

    fsm_order_ids = fields.Many2many(
        "fsm.order",
        "fsm_order_account_move_line_rel",
        "account_move_line_id",
        "fsm_order_id",
        string="FSM Orders",
        readonly=True,
        copy=False,
        help="Field service orders billed by this invoice line. Filled automatically "
        "when a sales order line that created a field service order is invoiced: its "
        "orders that are not invoiced yet and sit in an invoiceable stage are linked. "
        "The invoice's FSM Orders button lists them.",
    )
