# Copyright (C) 2018 Open Source Integrators
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class MaintenanceEquipment(models.Model):
    _inherit = "maintenance.equipment"

    is_fsm_equipment = fields.Boolean(
        string="Is a FSM Equipment",
        help="Set automatically when field service equipment is created for this "
        "equipment, cleared when that field service equipment is deleted. While set, "
        "a new maintenance request for it creates a field service order at the "
        "equipment's current location, if it has one.",
    )
