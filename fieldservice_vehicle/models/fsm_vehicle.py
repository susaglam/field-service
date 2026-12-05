# Copyright (C) 2018 Brian McMaster
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
from odoo import fields, models


class FSMVehicle(models.Model):
    _name = "fsm.vehicle"
    _description = "Field Service Vehicle"

    name = fields.Char(required=True)
    person_id = fields.Many2one(
        "fsm.person",
        string="Assigned Driver",
        help="Worker who drives this vehicle, shown in the Vehicles list and report. "
        "It is not synced with the worker's Default Vehicle; with the Fleet "
        "integration it is taken from the fleet vehicle's driver.",
    )

    _name_uniq = models.Constraint(
        "unique (name)",
        "Vehicle name already exists!",
    )
