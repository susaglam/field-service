# Copyright 2025 Patryk Pyczko (APSL-Nagarro)<ppyczko@apsl.net>
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import api, fields, models
from odoo.exceptions import ValidationError


class FSMDeliveryTimeRange(models.Model):
    _name = "fsm.delivery.time.range"
    _description = "Delivery Time Range"
    _order = "sequence, start_time asc"

    name = fields.Char(compute="_compute_name", store=True)
    start_time = fields.Float(
        required=True,
        help="Time of day this delivery slot begins, entered as hours:minutes, e.g. "
        "08:00 for a morning slot 08:00 - 12:00. Must be earlier than the end time; "
        "the slot's name is built from both. The slots are a reference list: no "
        "module in this installation books orders into them yet.",
    )
    end_time = fields.Float(
        required=True,
        help="Time of day this delivery slot ends, e.g. 12:00 for the morning slot "
        "08:00 - 12:00 and 17:00 for the afternoon slot 12:00 - 17:00. Must be later "
        "than the start time; slots may overlap.",
    )
    route_id = fields.Many2one(
        "fsm.route",
        string="Route",
        help="Specific route this time range applies to. "
        "Leave empty for global time ranges.",
    )
    sequence = fields.Integer(
        default=10,
        help="Customize the order of time ranges. Lower numbers are shown first.",
    )

    @api.depends("start_time", "end_time")
    def _compute_name(self):
        for record in self:
            start = "{:02d}:{:02d}".format(*divmod(int(record.start_time * 60), 60))
            end = "{:02d}:{:02d}".format(*divmod(int(record.end_time * 60), 60))
            record.name = f"{start} - {end}"

    @api.constrains("start_time", "end_time")
    def _check_time_range(self):
        for record in self:
            if record.start_time >= record.end_time:
                raise ValidationError(
                    self.env._(
                        "A delivery time range starts before it ends, e.g. 08:00 "
                        "to 12:00; %(range)s does not.",
                        range=record.name,
                    )
                )
