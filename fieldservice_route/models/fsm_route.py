# Copyright (C) 2019 Open Source Integrators
# Copyright (C) 2019 Serpent consulting Services
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
from odoo import fields, models


class FSMRoute(models.Model):
    _name = "fsm.route"
    _description = "Field Service Route"

    name = fields.Char(required=True)
    fsm_person_id = fields.Many2one(
        comodel_name="fsm.person",
        string="Person",
        help="The worker who drives this route. Orders that get a location on this "
        "route are assigned to this worker (an empty value clears their worker), and "
        "the route's day routes take this worker too.",
    )
    day_ids = fields.Many2many(
        comodel_name="fsm.route.day",
        string="Days",
        help="Weekdays on which this route is driven, e.g. Tuesday and Thursday for a "
        "route through Utrecht-Noord. A day route of this route can only be dated on "
        "one of these days.",
    )
    max_order = fields.Integer(
        string="Maximum Orders",
        default=0,
        help="How many orders one day route of this route may hold, e.g. 8 for "
        "a fitter who does eight visits a day; 0 means no limit.",
    )

    def run_on(self, date):
        """
        :param date: date
        :return: True if the route runs on the date, False otherwise.
        """
        if date:
            day_index = date.weekday()
            day = self.env.ref("fieldservice_route.fsm_route_day_" + str(day_index))
            return day in self.day_ids
