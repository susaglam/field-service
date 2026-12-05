# Copyright 2025 Camptocamp SA
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class FSMOrder(models.Model):
    _inherit = "fsm.order"

    timesheet_ids = fields.One2many(
        comodel_name="account.analytic.line",
        inverse_name="fsm_order_id",
        string="Timesheet",
        help="Hours logged on this order, e.g. 3 hours for the fitter installing a "
        "shower. The tab only appears when the order has a project; new lines default "
        "to the order's project and task, so the hours count on that project.",
    )
