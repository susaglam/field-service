# Copyright (C) 2019 Open Source Integrators
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
from odoo import api, fields, models


class FSMOrder(models.Model):
    _inherit = "fsm.order"

    vehicle_id = fields.Many2one(
        "fsm.vehicle",
        string="Vehicle",
        help="Vehicle used for this order. When you pick the assigned worker on the "
        "form, it is filled with that worker's default vehicle (or emptied if the "
        "worker has none); an order created with a worker and no vehicle gets it "
        "too. You can still change it afterwards.",
    )

    @api.model_create_multi
    def create(self, vals_list):
        # The onchange below fills the form; an order created in code (a sale,
        # a recurring order, an import) never runs it, and calling it here ran
        # on an empty recordset and filled nothing.
        persons = self.env["fsm.person"]
        for vals in vals_list:
            if not vals.get("vehicle_id") and vals.get("person_id"):
                vehicle = persons.browse(vals["person_id"]).vehicle_id
                if vehicle:
                    vals["vehicle_id"] = vehicle.id
        return super().create(vals_list)

    @api.onchange("person_id")
    def _onchange_person_id(self):
        self.vehicle_id = (
            self.person_id
            and self.person_id.vehicle_id
            and self.person_id.vehicle_id.id
            or False
        )
