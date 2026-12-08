# Copyright 2026 Binhex
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
from odoo import fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    fsm_appointment_reschedule_window_days = fields.Integer(
        string="Reschedule Window (days)",
        default=14,
        config_parameter="fieldservice_appointment_confirmation.reschedule_window_days",
        help="How many days ahead the customer may move an appointment to. "
        "Default 14: on 1 March the customer can pick a slot up to 15 March.",
    )
    fsm_appointment_slot_duration_hours = fields.Float(
        string="Reschedule Slot Duration (hours)",
        default=1.0,
        config_parameter="fieldservice_appointment_confirmation.slot_duration_hours",
        help="Step, in hours, between the start times offered to the customer "
        "when rescheduling. 1 offers 08:00, 09:00, 10:00...; 2 offers 08:00, "
        "10:00, 12:00...",
    )
