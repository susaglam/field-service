# Copyright 2025 Patryk Pyczko (APSL-Nagarro)<ppyczko@apsl.net>
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import fields, models


class FieldServiceStressDay(models.Model):
    _name = "fsm.stress.day"
    _description = "High-Demand Days"

    name = fields.Char(string="Description", required=True)
    date = fields.Date(
        string="Stress Day",
        required=True,
        help="A date with extra high demand, e.g. the first Monday after the summer "
        "construction holiday, when many renovation jobs start again. Each date can "
        "exist only once. It is a marker for planners: no module in this installation "
        "changes planning because of it yet.",
    )

    _unique_stress_day = models.Constraint(
        "unique(date)",
        "A stress day with this date already exists!",
    )
