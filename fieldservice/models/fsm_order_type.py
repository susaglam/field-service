# Copyright (C) 2019 Open Source Integrators
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class FSMOrderType(models.Model):
    _name = "fsm.order.type"
    _description = "Field Service Order Type"

    name = fields.Char(required=True)

    internal_type = fields.Selection(
        selection=[("fsm", "FSM")],
        default="fsm",
        help="Tells Odoo which built-in flow work orders of this type follow. FSM is "
        "a plain field service visit. Extra modules add values: Repair creates a "
        "repair order per equipment, Maintenance creates maintenance requests for the "
        "order's equipment.",
    )
