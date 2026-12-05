# Copyright (C) 2021 Akretion
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class FSMStage(models.Model):
    _inherit = "fsm.stage"

    is_invoiceable = fields.Boolean(
        copy=False,
        help="Tick this on each stage in which an order is ready to invoice, e.g. "
        "Completed. When a sale that created field service orders is invoiced, only "
        "its orders in a ticked stage are linked to the invoice lines. If no stage is "
        "ticked, orders in any stage are linked.",
    )

    def _get_invoiceable_stage(self):
        """
        override this method to define invoiceable stage
        by other criteria
        :return:
        """
        return self.search([("is_invoiceable", "=", True)])
