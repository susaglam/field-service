# Copyright (C) 2019 Open Source Integrators
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).

from odoo import fields, models


class FSMActivity(models.Model):
    _name = "fsm.activity"
    _description = "Field Service Activity"

    name = fields.Char(
        required=True,
        readonly=True,
    )
    required = fields.Boolean(
        default=False,
        readonly=True,
        help="Tick when this step must be done before the work order can be "
        "completed. Completing an order while a required activity is still To Do is "
        "refused; cancel the activity if it no longer applies. Set it on the template "
        "to apply it to every order made from it.",
    )
    sequence = fields.Integer()
    completed = fields.Boolean(
        default=False,
        help="Technical: ticked automatically when the activity is marked Complete. "
        "The visible progress is in the State column.",
    )
    completed_on = fields.Datetime(
        readonly=True,
        help="Date and time the activity was marked Complete on the work order. "
        "Filled in automatically by the Complete button and cannot be edited.",
    )
    completed_by = fields.Many2one(
        "res.users",
        readonly=True,
        help="The user who clicked Complete for this activity, for example the fitter "
        "who checked the water pressure. Filled in automatically and cannot be "
        "edited.",
    )
    ref = fields.Char(
        "Reference",
        readonly=True,
        help="Optional code or reference for this step, such as a checklist item "
        "number or the number of the test form to fill in. Copied from the template "
        "to the order; editable while the activity is To Do.",
    )
    fsm_order_id = fields.Many2one(
        "fsm.order",
        "FSM Order",
        help="Technical: the work order whose Activities tab lists this activity. "
        "Empty for activities that belong to a template.",
    )
    fsm_template_id = fields.Many2one(
        "fsm.template",
        "FSM Template",
        help="Technical: the template whose Activities tab lists this activity. Its "
        "activities are copied onto a work order when that template is chosen on the "
        "order.",
    )
    state = fields.Selection(
        [("todo", "To Do"), ("done", "Completed"), ("cancel", "Cancelled")],
        readonly=True,
        default="todo",
        help="State. Current state of the record.",
    )

    def action_done(self):
        self.write(
            {
                "completed": True,
                "completed_on": fields.Datetime.now(),
                "completed_by": self.env.user.id,
                "state": "done",
            }
        )

    def action_cancel(self):
        self.state = "cancel"
