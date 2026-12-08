# Copyright (C) 2018 - TODAY, Open Source Integrators
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import api, fields, models


class FSMEquipment(models.Model):
    _name = "fsm.equipment"
    _description = "Field Service Equipment"
    _inherit = ["mail.thread", "mail.activity.mixin", "fsm.model.mixin"]
    _stage_type = "equipment"

    name = fields.Char(
        required=True,
        help="Equipment name / asset label.",
    )
    person_id = fields.Many2one(
        "fsm.person",
        string="Assigned Operator",
        help="Worker / owner responsible for this equipment.",
    )
    location_id = fields.Many2one(
        "fsm.location",
        string="Assigned Location",
        help="Where the equipment currently resides.",
    )
    notes = fields.Html(
        help="Free-text notes about the equipment.",
    )
    territory_id = fields.Many2one(
        "res.territory",
        string="Territory",
        compute="_compute_territory_id",
        store=True,
        readonly=False,
    )
    branch_id = fields.Many2one(
        "res.branch",
        string="Branch",
        compute="_compute_branch_id",
        store=True,
        readonly=False,
    )
    district_id = fields.Many2one(
        "res.district",
        string="District",
        compute="_compute_district_id",
        store=True,
        readonly=False,
    )
    region_id = fields.Many2one(
        "res.region",
        string="Region",
        compute="_compute_region_id",
        store=True,
        readonly=False,
    )
    current_location_id = fields.Many2one(
        "fsm.location",
        string="Current Location",
        help="Tracked current location (may differ from location_id if equipment was "
        "moved).",
    )
    managed_by_id = fields.Many2one(
        "res.partner",
        string="Managed By",
        help="Contact or company that looks after this equipment, for example the "
        "installer or service company that holds the maintenance contract. For "
        "reference only: no rule in Field Service uses it.",
    )
    owned_by_id = fields.Many2one(
        "res.partner",
        string="Owned By",
        help="Contact or company that owns this equipment, for example the homeowner "
        "who bought the boiler, as opposed to the party that maintains it (Managed "
        "By). For reference only: no rule in Field Service uses it.",
    )
    parent_id = fields.Many2one(
        "fsm.equipment",
        string="Parent",
        help="Parent equipment (e.g. boiler → pump component).",
    )
    child_ids = fields.One2many(
        "fsm.equipment",
        "parent_id",
        string="Children",
        help="Sub-components of this equipment.",
    )
    color = fields.Integer("Color Index")
    order_count = fields.Integer(
        compute="_compute_order_count",
        string="Orders",
        help="Number of service orders that list this equipment, open and closed. "
        "The Orders button on the form opens them.",
    )
    company_id = fields.Many2one(
        "res.company",
        string="Company",
        required=True,
        index=True,
        default=lambda self: self.env.company,
        help="Company related to this equipment",
    )

    _name_uniq = models.Constraint(
        "unique (name)",
        "Equipment name already exists!",
    )

    @api.depends("location_id")
    def _compute_territory_id(self):
        for rec in self:
            rec.territory_id = rec.location_id.territory_id

    @api.depends("territory_id")
    def _compute_branch_id(self):
        for rec in self:
            rec.branch_id = rec.territory_id.branch_id

    @api.depends("branch_id")
    def _compute_district_id(self):
        for rec in self:
            rec.district_id = rec.branch_id.district_id

    @api.depends("district_id")
    def _compute_region_id(self):
        for rec in self:
            rec.region_id = rec.district_id.region_id

    def _compute_order_count(self):
        # self.ids holds no NewId: an equipment being created counts 0.
        groups = self.env["fsm.order"]._read_group(
            [("equipment_ids", "in", self.ids)], ["equipment_ids"], ["__count"]
        )
        counts = {equipment.id: count for equipment, count in groups}
        for equipment in self:
            equipment.order_count = counts.get(equipment.id, 0)

    def action_view_orders(self):
        """The service orders of this equipment; a new one starts with it."""
        self.ensure_one()
        action = self.env["ir.actions.act_window"]._for_xml_id(
            "fieldservice.action_fsm_operation_order"
        )
        action["domain"] = [("equipment_ids", "in", self.ids)]
        action["context"] = {
            "default_equipment_ids": self.ids,
            "default_location_id": self.current_location_id.id,
        }
        return action
