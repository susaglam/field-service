# Copyright (C) 2020 Brian McMaster
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
from odoo import fields, models


class FSMPersonCalendarFilter(models.Model):
    """Assigned Worker Calendar Filter"""

    _name = "fsm.person.calendar.filter"
    _description = "FSM Person Calendar Filter"

    user_id = fields.Many2one(
        "res.users",
        "Me",
        required=True,
        default=lambda self: self.env.user,
        ondelete="cascade",
        help="Technical: the user whose orders calendar lists this worker in its side "
        "panel. Each user keeps their own list of workers there.",
    )
    person_id = fields.Many2one(
        "fsm.person",
        "FSM Worker",
        required=True,
        help="Technical: a worker the user added to the side panel of the orders "
        "calendar, so the orders assigned to that worker can be shown or hidden with "
        "one click. Each worker can be added only once per user.",
    )
    active = fields.Boolean(default=True)
    person_checked = fields.Boolean(
        default=True,
        help="Technical: whether this worker's checkbox in the orders calendar side "
        "panel is ticked, meaning their orders are shown. Odoo saves it so the choice "
        "is kept on the next visit.",
    )

    _user_id_fsm_person_id_unique = models.Constraint(
        "UNIQUE(user_id,person_id)",
        "You cannot have the same worker twice.",
    )
