# Copyright 2022 Tecnativa - Víctor Martínez
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import api, fields, models


class FsmModelMixin(models.AbstractModel):
    _name = "fsm.model.mixin"
    _description = "Fsm Model Mixin"
    _stage_type = ""

    stage_id = fields.Many2one(
        "fsm.stage",
        string="Stage",
        index=True,
        copy=False,
        group_expand="_read_group_stage_ids",
        default=lambda self: self._default_stage_id(),
        help="Lifecycle step of this location, worker or equipment, for example "
        "Prospect, Active, Retired. Stages per type are set up under Configuration, "
        "Stages; the Next Stage and Previous Stage buttons step through them in "
        "sequence order. New records start in the first stage of their type.",
    )
    hide = fields.Boolean(
        help="Technical: turned on when a location, worker or equipment is moved to "
        "the last stage of its type through the form or the stage buttons, and off "
        "when moved elsewhere. No view or rule reads it."
    )

    @api.model
    def _read_group_stage_ids(self, stages, domain):
        return self.env["fsm.stage"].search([("stage_type", "=", self._stage_type)])

    def _default_stage_id(self):
        return self.env["fsm.stage"].search(
            [("stage_type", "=", self._stage_type)], limit=1
        )

    def new_stage(self, operator):
        seq = self.stage_id.sequence
        order_by = "asc" if operator == ">" else "desc"
        new_stage = self.env["fsm.stage"].search(
            [("stage_type", "=", self._stage_type), ("sequence", operator, seq)],
            order=f"sequence {order_by}",
            limit=1,
        )
        if new_stage:
            self.stage_id = new_stage
            self._onchange_stage_id()

    def next_stage(self):
        self.new_stage(">")

    def previous_stage(self):
        self.new_stage("<")

    @api.onchange("stage_id")
    def _onchange_stage_id(self):
        # get last stage
        heighest_stage = self.env["fsm.stage"].search(
            [("stage_type", "=", self._stage_type)], order="sequence desc", limit=1
        )
        self.hide = self.stage_id.name == heighest_stage.name
