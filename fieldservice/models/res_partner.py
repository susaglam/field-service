# Copyright (C) 2018 - TODAY, Open Source Integrators
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import api, fields, models


class ResPartner(models.Model):
    _inherit = "res.partner"

    type = fields.Selection(
        selection_add=[("fsm_location", "Location")],
        help="Kind of address: contact, invoice, delivery, other or Location. "
        "Location is added by Field Service: on save the contact becomes a Field "
        "Service location where orders can be planned, placed under its parent "
        "company's location if that has one, for example a customer's renovation "
        "address.",
    )
    fsm_location = fields.Boolean(
        "Is a FS Location",
        help="Ticked automatically once a Field Service location exists for this "
        "contact: through the Convert to FS Location button, by choosing the address "
        "type Location, or by creating a location for it. Read-only; such contacts "
        "are not offered as a location's Primary Contact.",
    )
    fsm_person = fields.Boolean(
        "Is a FS Worker",
        help="Ticked automatically once this contact is a Field Service worker: "
        "through the Convert to FS Worker button or by creating a worker for it. "
        "Read-only; orders can then be assigned to this person.",
    )
    fsm_location_ids = fields.One2many(
        comodel_name="fsm.location",
        string="Related FS Location",
        inverse_name="partner_id",
        readonly=True,
        help="Technical: the Field Service location built on this contact (normally "
        "one), used to avoid creating a second location when the contact is converted "
        "or set to type Location.",
    )
    service_location_id = fields.Many2one(
        "fsm.location",
        string="Primary Service Location",
        help="The Field Service location this contact belongs to or is usually served "
        "at, for example a tenant's apartment or the customer's home. The contact "
        "counts under the location's Contacts button (sub-locations included).",
    )
    owned_location_ids = fields.One2many(
        "fsm.location",
        "owner_id",
        string="Owned Locations",
        domain=[("parent_id", "=", False)],
        help="Technical: the top-level Field Service locations (without a parent "
        "location) owned by this contact. The Owned Locations button counts all "
        "locations owned by this contact or its child contacts, sub-locations "
        "included.",
    )
    owned_location_count = fields.Integer(
        compute="_compute_owned_location_count", string="# of Owned Locations"
    )

    def _compute_owned_location_count(self):
        for partner in self:
            partner.owned_location_count = self.env["fsm.location"].search_count(
                [("owner_id", "child_of", partner.id)]
            )

    def action_open_owned_locations(self):
        for partner in self:
            owned_location_ids = self.env["fsm.location"].search(
                [("owner_id", "child_of", partner.id)]
            )
            action = self.env.ref("fieldservice.action_fsm_location").sudo().read()[0]
            action["context"] = {}
            if len(owned_location_ids) > 1:
                action["domain"] = [("id", "in", owned_location_ids.ids)]
            elif len(owned_location_ids) == 1:
                action["views"] = [
                    (self.env.ref("fieldservice.fsm_location_form_view").id, "form")
                ]
                action["res_id"] = owned_location_ids.ids[0]
            return action

    def action_fsm_convert_to_location(self):
        self.ensure_one()
        self.env["fsm.wizard"].action_convert_location(self)

    def action_fsm_convert_to_person(self):
        self.ensure_one()
        self.env["fsm.wizard"].action_convert_person(self)

    def _create_missing_fsm_location(self):
        # fsm.location.create() is creating this partner itself; converting it
        # here as well would give the partner a second location.
        if self.env.context.get("creating_fsm_location"):
            return
        for rec in self:
            if rec.type != "fsm_location":
                continue
            if not rec.fsm_location_ids:
                self.env["fsm.wizard"].action_convert_location(rec)

    def write(self, vals):
        # OVERRIDE to create the fsm.location for partners of type = fsm_location
        res = super().write(vals)
        if "type" in vals:
            self._create_missing_fsm_location()
        return res

    @api.model_create_multi
    def create(self, vals_list):
        # OVERRIDE to create the fsm.location for partners of type = fsm_location
        records = super().create(vals_list)
        records._create_missing_fsm_location()
        return records
