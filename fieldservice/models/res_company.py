# Copyright (C) 2019 - TODAY, Open Source Integrators
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class ResCompany(models.Model):
    _inherit = "res.company"

    auto_populate_persons_on_location = fields.Boolean(
        string="Auto-populate Workers on Location based on Territory",
        help="When on, choosing or changing the Territory on a location form adds the "
        "Field Service workers of that territory to the location's Preferred Workers. "
        "Example: a new address in territory Utrecht-Noord gets the two fitters who "
        "cover that area. The workers per territory are set on the territory itself.",
    )
    auto_populate_equipments_on_order = fields.Boolean(
        string="Auto-populate Equipments on Order based on Location",
        help="When on, a new order that has no equipment yet gets all equipment "
        "currently placed at its location (same company) added automatically, so the "
        "technician sees what is installed there, for example the boiler and the "
        "shower pump. Only available when Manage Equipment is on.",
    )
    search_on_complete_name = fields.Boolean(
        string="Search Location By Hierarchy",
        help="Has no effect in this version: searching for a location always matches "
        "its full hierarchy name, parent locations and reference included. Typing "
        "'Tower A' therefore also finds 'Tower A / Floor 2 / Unit 12', whether this "
        "box is ticked or not.",
    )

    fsm_order_request_late_lowest = fields.Float(
        string="Hours of Buffer for Lowest Priority FS Orders",
        default=72,
        help="Hours added to the Earliest Request Date to fill the Latest Request "
        "Date when a new order with priority Normal (no star) is created without one. "
        "Default 72: a request made Monday 09:00 is due by Thursday 09:00.",
    )
    fsm_order_request_late_low = fields.Float(
        string="Hours of Buffer for Low Priority FS Orders",
        default=48,
        help="Hours added to the Earliest Request Date to fill the Latest Request "
        "Date when a new order with priority Low (1 star) is created without one. "
        "Default 48: a request made Monday 09:00 is due by Wednesday 09:00.",
    )
    fsm_order_request_late_medium = fields.Float(
        string="Hours of Buffer for Medium Priority FS Orders",
        default=24,
        help="Hours added to the Earliest Request Date to fill the Latest Request "
        "Date when a new order with priority High (2 stars) is created without one. "
        "Default 24: a request made Monday 09:00 is due by Tuesday 09:00.",
    )
    fsm_order_request_late_high = fields.Float(
        string="Hours of Buffer for High Priority FS Orders",
        default=8,
        help="Hours added to the Earliest Request Date to fill the Latest Request "
        "Date when a new order with priority Urgent (3 stars) is created without one. "
        "Default 8: a request made Monday 09:00 is due by Monday 17:00.",
    )
