# Copyright 2025 Patryk Pyczko (APSL-Nagarro)<ppyczko@apsl.net>
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import fields, models


class FieldServiceBlackoutDay(models.Model):
    _name = "fsm.blackout.day"
    _description = "Blackout Days (No Service)"

    name = fields.Char(string="Description", required=True)
    date = fields.Date(
        string="Blackout Day",
        required=True,
        help="Date on which no field service work may be planned, e.g. 27 April "
        "(King's Day). Each date can exist only once. It takes effect through "
        "blackout groups linked to a route: orders on that route cannot be scheduled "
        "to start on this day (only at the given postal code, if one is filled in).",
    )

    _unique_blackout_day = models.Constraint(
        "unique(date)",
        "A blackout day with this date already exists!",
    )
