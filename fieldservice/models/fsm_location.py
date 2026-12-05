# Copyright (C) 2018 - TODAY, Open Source Integrators
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from typing import Self

from odoo import api, fields, models


class FSMLocation(models.Model):
    _name = "fsm.location"
    _inherits = {"res.partner": "partner_id"}
    _inherit = ["mail.thread", "mail.activity.mixin", "fsm.model.mixin"]
    _description = "Field Service Location"
    _parent_name = "parent_id"
    _parent_store = True
    _stage_type = "location"
    _rec_names_search = ["complete_name"]

    direction = fields.Char(
        help="How to reach the work spot at this location, for example: enter via the "
        "rear gate, bathroom on the second floor. Work orders here and at its "
        "sub-locations show it under Location Directions, after the directions of any "
        "parent location."
    )
    partner_id = fields.Many2one(
        "res.partner",
        string="Related Partner",
        required=True,
        ondelete="restrict",
        delegate=True,
        bypass_search_access=True,
        help="Linked partner record that holds the customer-facing name and addresses.",
    )
    owner_id = fields.Many2one(
        "res.partner",
        string="Related Owner",
        required=True,
        ondelete="restrict",
        bypass_search_access=True,
        help="Owner of this location (the customer that contracts with us). "
        "Leave it empty and it is filled in on save: a sub-location takes the "
        "owner of its parent location, a top-level location owns itself.",
    )
    contact_id = fields.Many2one(
        "res.partner",
        string="Primary Contact",
        domain="[('is_company', '=', False), ('fsm_location', '=', False)]",
        index=True,
        help="The person to call or meet on site, for example the homeowner or the "
        "site manager. Only individual contacts can be chosen, not companies. With "
        "the Field Service portal module, this contact's portal user can see the "
        "location and its work orders.",
    )
    description = fields.Char(
        help="Short note that tells this location apart, shown on the location form "
        "and searchable in the location list. Example: ground-floor apartment, key at "
        "the neighbours."
    )
    territory_id = fields.Many2one(
        "res.territory",
        string="Territory",
        help="Which sales/service territory this location belongs to.",
    )
    branch_id = fields.Many2one(
        "res.branch",
        string="Branch",
        help="Sub-territory / branch grouping below the territory.",
    )
    district_id = fields.Many2one(
        "res.district",
        string="District",
        help="Sub-branch / district grouping below the branch.",
    )
    region_id = fields.Many2one(
        "res.region",
        string="Region",
        help="Top-level region grouping above the territory.",
    )
    territory_manager_id = fields.Many2one(
        string="Primary Assignment", related="territory_id.person_id"
    )
    district_manager_id = fields.Many2one(
        string="District Manager", related="district_id.partner_id"
    )
    region_manager_id = fields.Many2one(
        string="Region Manager", related="region_id.partner_id"
    )
    branch_manager_id = fields.Many2one(
        string="Branch Manager", related="branch_id.partner_id"
    )

    calendar_id = fields.Many2one(
        "resource.calendar",
        string="Office Hours",
        help="Working hours calendar for this location.",
    )
    parent_id = fields.Many2one(
        "fsm.location",
        string="Parent",
        index=True,
        help="The larger location this one is part of, for nesting such as Building / "
        "Floor 2 / Bathroom. Picking a parent copies its owner, contact, address and "
        "territory here, and the parent's sub-location, equipment and contact counts "
        "include this location.",
    )
    parent_path = fields.Char(
        index=True,
        help="Technical: path of parent location ids, kept by Odoo so that searches "
        "over a location and all its sub-locations stay fast.",
    )
    child_ids = fields.One2many(
        string="Children Locations",
        comodel_name="fsm.location",
        inverse_name="parent_id",
        readonly=True,
        help="Sub-locations of this location.",
    )
    notes = fields.Html(
        string="Location Notes",
        help="Free-text dispatcher notes (parking, gate codes, customer preferences).",
    )
    person_ids = fields.One2many(
        "fsm.location.person",
        "location_id",
        string="Workers",
        help="Workers assigned to service this location.",
    )
    team_id = fields.Many2one(
        comodel_name="fsm.team",
        help="Default team assigned to orders in this location",
    )
    contact_count = fields.Integer(
        string="Contacts Count", compute="_compute_contact_count"
    )
    equipment_count = fields.Integer(
        string="Equipment", compute="_compute_equipment_count"
    )
    sublocation_count = fields.Integer(
        string="Sub Locations", compute="_compute_sublocation_count"
    )
    complete_name = fields.Char(
        compute="_compute_complete_name",
        recursive=True,
        store=True,
    )
    complete_direction = fields.Char(
        compute="_compute_complete_direction",
        store=True,
        recursive=True,
    )

    # This field is added for backward compatibility. But it's deprecated.
    # Use `parent_id` instead.
    # TODO: Remove this field in the 19.0 migration.
    fsm_parent_id = fields.Many2one(
        string="Deprecated Parent",
        related="parent_id",
        help="Parent FSM location — use to model multi-site customers (e.g. HQ → site "
        "→ floor → room).",
    )

    @api.model_create_multi
    def create(self, vals_list):
        # A location saved without a contact gets a new delegated partner: typed
        # "fsm_location" and filed under the owner. The owner falls back to the
        # parent location's owner, and a root location owns itself.
        # A location made for an EXISTING contact leaves that contact's type and
        # parent alone. The ORM writes delegated values onto an existing partner,
        # and that partner is usually a customer used on quotes and invoices
        # (cs_project_fieldservice creates locations this way).
        new_partner_indexes = []
        root_indexes = []
        for index, vals in enumerate(vals_list):
            vals["fsm_location"] = True
            if vals.get("partner_id"):
                continue
            new_partner_indexes.append(index)
            vals.setdefault("type", "fsm_location")
            if not vals.get("owner_id"):
                parent_id = vals.get("parent_id") or vals.get("fsm_parent_id")
                if parent_id:
                    vals["owner_id"] = self.browse(parent_id).owner_id.id
                if not vals.get("owner_id"):
                    # Placeholder for the required field, replaced below by the
                    # location's own partner once that partner exists.
                    root_indexes.append(index)
                    vals["owner_id"] = self.env.company.partner_id.id
        locations = super(
            FSMLocation, self.with_context(creating_fsm_location=True)
        ).create(vals_list)
        for index in new_partner_indexes:
            location = locations[index]
            if index in root_indexes:
                location.owner_id = location.partner_id
                location.partner_id.parent_id = False
            elif location.partner_id.parent_id != location.owner_id:
                location.partner_id.parent_id = location.owner_id
        return locations

    @api.depends("partner_id.name", "parent_id.complete_name", "ref")
    def _compute_complete_name(self):
        for loc in self:
            name = loc.partner_id.name
            if loc.ref:
                name = f"[{loc.ref}] {name}"
            if loc.parent_id:
                name = f"{loc.parent_id.complete_name} / {name}"
            loc.complete_name = name

    @api.depends("direction", "parent_id.complete_direction")
    def _compute_complete_direction(self):
        for rec in self:
            parent_direction = rec.parent_id.complete_direction
            complete_direction = (parent_direction or "") + (rec.direction or "")
            rec.complete_direction = complete_direction or False

    @api.onchange("parent_id")
    def _onchange_parent_id(self):
        self.owner_id = self.parent_id.owner_id
        self.contact_id = self.parent_id.contact_id
        self.direction = self.parent_id.direction
        self.street = self.parent_id.street
        self.street2 = self.parent_id.street2
        self.city = self.parent_id.city
        self.zip = self.parent_id.zip
        self.state_id = self.parent_id.state_id
        self.country_id = self.parent_id.country_id
        self.tz = self.parent_id.tz
        self.territory_id = self.parent_id.territory_id

    @api.onchange("territory_id")
    def _onchange_territory_id(self):
        self.territory_manager_id = self.territory_id.person_id or False
        self.branch_id = self.territory_id.branch_id or False
        if self.env.company.auto_populate_persons_on_location:
            person_vals_list = []
            for person in self.territory_id.person_ids:
                person_vals_list.append(
                    (0, 0, {"person_id": person.id, "sequence": 10})
                )
            self.person_ids = self.territory_id and person_vals_list or False

    @api.onchange("branch_id")
    def _onchange_branch_id(self):
        self.branch_manager_id = self.territory_id.branch_id.partner_id or False
        self.district_id = self.branch_id.district_id or False

    @api.onchange("district_id")
    def _onchange_district_id(self):
        self.district_manager_id = self.branch_id.district_id.partner_id or False
        self.region_id = self.district_id.region_id or False

    @api.onchange("region_id")
    def _onchange_region_id(self):
        self.region_manager_id = self.region_id.partner_id or False

    def action_view_contacts(self):
        """
        This function returns an action that display existing contacts
        of given fsm location id and its child locations. It can
        either be a in a list or in a form view, if there is only one
        contact to show.
        """
        action = self.env["ir.actions.act_window"]._for_xml_id(
            "contacts.action_contacts"
        )
        action["context"] = dict(self.env.context, default_service_location_id=self.id)
        domain = [("service_location_id", "child_of", self.ids)]
        contacts = self.env["res.partner"].search(domain)
        if len(contacts) == 1:
            action["views"] = [(None, "form")]
            action["res_id"] = contacts.id
        else:
            action["domain"] = domain
        return action

    def _compute_contact_count(self):
        if not self.ids:  # pragma: no cover
            self.contact_count = 0
            return
        count_by_location = dict[Self, int](
            self.env["res.partner"]._read_group(
                domain=[("service_location_id", "child_of", self.ids)],
                groupby=["service_location_id"],
                aggregates=["__count"],
            )
        )
        for loc in self:
            loc.contact_count = sum(
                contact_count
                for location, contact_count in count_by_location.items()
                if location.parent_path.startswith(loc.parent_path)
            )

    def action_view_equipment(self):
        """
        This function returns an action that display existing
        equipment of given fsm location id. It can either be a in
        a list or in a form view, if there is only one equipment to show.
        """
        action = self.env["ir.actions.act_window"]._for_xml_id(
            "fieldservice.action_fsm_equipment"
        )
        domain = [("location_id", "child_of", self.ids)]
        equipment = self.env["fsm.equipment"].search(domain)
        if len(equipment) == 1:
            action["views"] = [(None, "form")]
            action["res_id"] = equipment.id
        else:
            action["domain"] = domain
        return action

    def _compute_sublocation_count(self):
        if not self.ids:  # pragma: no cover
            self.sublocation_count = 0
            return
        count_by_location = dict[Self, int](
            self.env["fsm.location"]._read_group(
                domain=[
                    ("parent_id", "child_of", self.ids),
                    ("parent_id", "!=", False),
                ],
                groupby=["parent_id"],
                aggregates=["__count"],
            )
        )
        for loc in self:
            loc.sublocation_count = sum(
                child_count
                for location, child_count in count_by_location.items()
                if location.parent_path.startswith(loc.parent_path)
            )

    def action_view_sublocation(self):
        """
        This function returns an action that display existing
        sub-locations of a given fsm location id. It can either be a in
        a list or in a form view, if there is only one sub-location to show.
        """
        action = self.env["ir.actions.act_window"]._for_xml_id(
            "fieldservice.action_fsm_location"
        )
        domain = [("parent_id", "child_of", self.ids), ("id", "not in", self.ids)]
        sublocations = self.env["fsm.location"].search(domain)
        if len(sublocations) == 1:
            action["views"] = [(None, "form")]
            action["res_id"] = sublocations.id
        else:
            action["domain"] = domain
        return action

    def geo_localize(self):
        return self.partner_id.geo_localize()

    def _compute_equipment_count(self):
        if not self.ids:  # pragma: no cover
            self.equipment_count = 0
            return
        count_by_location = dict[Self, int](
            self.env["fsm.equipment"]._read_group(
                domain=[("location_id", "child_of", self.ids)],
                groupby=["location_id"],
                aggregates=["__count"],
            )
        )
        for loc in self:
            loc.equipment_count = sum(
                equipment_count
                for location, equipment_count in count_by_location.items()
                if location.parent_path.startswith(loc.parent_path)
            )

    @api.onchange("country_id")
    def _onchange_country_id(self):
        if self.country_id and self.country_id != self.state_id.country_id:
            self.state_id = False

    @api.onchange("state_id")
    def _onchange_state(self):
        if self.state_id.country_id:
            self.country_id = self.state_id.country_id


class FSMPerson(models.Model):
    _inherit = "fsm.person"

    location_ids = fields.One2many(
        "fsm.location.person",
        "person_id",
        string="Linked Locations",
        help="Locations where this worker is a preferred worker; the same links as "
        "the Preferred Workers tab on each location. When you request workers on a "
        "work order, the list opens filtered on workers linked to that order's "
        "location.",
    )
