# Copyright (C) 2019 - TODAY, Open Source Integrators
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import api, fields, models


class FSMStage(models.Model):
    _inherit = "fsm.stage"

    @api.model
    def _default_sub_stage(self):
        return self.env["fsm.stage.status"].search([("name", "=", "Default")])

    sub_stage_id = fields.Many2one(
        "fsm.stage.status",
        string="Default Sub-Status",
        store=True,
        default=lambda self: self._default_sub_stage(),
        help="Sub-status an order gets when it enters this stage; new orders in the "
        "default stage start with it too. Choosing it resets Potential Sub-Statuses "
        "to just this one. Applies to order stages only.",
    )
    sub_stage_ids = fields.Many2many(
        "fsm.stage.status",
        "fsm_sub_stage_rel",
        "fsm_stage_id",
        "sub_stage_id",
        string="Potential Sub-Statuses",
        help="Sub-statuses users can pick on an order while it is in this stage, "
        "besides the default one, e.g. Waiting for parts and Customer not home. "
        "Applies to order stages only.",
    )

    @api.onchange("sub_stage_id")
    def onchange_sub_stage_id(self):
        if self.sub_stage_id:
            self.sub_stage_ids = [(6, 0, [self.sub_stage_id.id])]
