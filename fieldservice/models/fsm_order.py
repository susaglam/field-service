# Copyright (C) 2018 Open Source Integrators
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

import warnings
from datetime import datetime, timedelta

from markupsafe import Markup

from odoo import Command, api, fields, http, models
from odoo.exceptions import UserError, ValidationError

from . import fsm_stage

# Orders reach "Completed" through action_complete(): modules hook their checks
# there (fieldservice_activity: required activities, fieldservice_stock: the
# transfers). The kanban and the statusbar write stage_id directly, so write()
# refuses "Completed" unless action_complete() asked for it. That permission must
# not come from the client: a context key travels over JSON-RPC, and any user
# could send bypass_order_completed_stage=True and skip those checks. The marker
# below is an object, which JSON cannot carry. Server code that runs outside an
# HTTP request (tests, crons, the shell) may still pass the historical True.
_COMPLETING = object()

# The three values of an order's schedule; _calc_scheduled_dates() completes
# the one a write leaves out from the order's other two.
SCHEDULE_FIELDS = ("scheduled_date_start", "scheduled_duration", "scheduled_date_end")


class FSMOrder(models.Model):
    _name = "fsm.order"
    _description = "Field Service Order"
    _inherit = ["mail.thread", "mail.activity.mixin"]

    def _default_stage_id(self):
        stage = self.env["fsm.stage"].search(
            [
                ("stage_type", "=", "order"),
                ("is_default", "=", True),
                ("company_id", "in", (self.env.company.id, False)),
            ],
            order="sequence asc",
            limit=1,
        )
        if stage:
            return stage
        raise ValidationError(
            self.env._(
                "No field service order stage is the default one for this company, "
                "so a new order has no stage to start in. Tick 'Is a default stage' "
                "on an order stage under Field Service > Configuration > Stages."
            )
        )

    def _default_team_id(self):
        team = self.env["fsm.team"].search(
            [("company_id", "in", (self.env.company.id, False))],
            order="sequence asc",
            limit=1,
        )
        if team:
            return team
        raise ValidationError(
            self.env._(
                "There is no field service team for this company yet, and every "
                "order needs one. Create a team under Field Service > "
                "Configuration > Teams."
            )
        )

    @api.depends(
        "location_id",
    )
    def _compute_team_id(self):
        cached_teams = dict()
        for order in self:
            team = order.location_id.team_id
            if not team:
                order_key = order.env.company
                team = cached_teams.get(order_key)
                if not team:
                    team = cached_teams[order_key] = order._default_team_id()

            order.team_id = team

    def _default_request_early(self):
        return fields.Datetime.now().replace(second=0)

    @api.depends("date_start", "date_end")
    def _compute_duration(self):
        for rec in self:
            duration = 0.0
            if rec.date_start and rec.date_end:
                start = fields.Datetime.from_string(rec.date_start)
                end = fields.Datetime.from_string(rec.date_end)
                delta = end - start
                duration = delta.total_seconds() / 3600
            rec.duration = duration

    @api.depends("stage_id")
    def _get_stage_color(self):
        """Get stage color"""
        self.custom_color = self.stage_id.custom_color or "#FFFFFF"

    def _track_log_get_default_subtype(self, track_init_values):
        # saas-19.4 renamed mail.thread._track_subtype(init_values) to this.
        # Under the old name the override was never called, so completed and
        # cancelled orders were logged without their notification subtype.
        self.ensure_one()
        if "stage_id" in track_init_values:
            if self.stage_id.id == self.env.ref("fieldservice.fsm_stage_completed").id:
                return self.env.ref("fieldservice.mt_order_completed")
            elif (
                self.stage_id.id == self.env.ref("fieldservice.fsm_stage_cancelled").id
            ):
                return self.env.ref("fieldservice.mt_order_cancelled")
        return super()._track_log_get_default_subtype(track_init_values)

    stage_id = fields.Many2one(
        "fsm.stage",
        string="Stage",
        tracking=True,
        index=True,
        copy=False,
        group_expand="_read_group_stage_ids",
        default=lambda self: self._default_stage_id(),
        help="Current stage of this Field Service order — drives the order workflow "
        "(Draft → Scheduled → Assigned → En Route → Completed/Cancelled).",
    )
    is_closed = fields.Boolean(
        "Is closed",
        related="stage_id.is_closed",
    )
    priority = fields.Selection(
        fsm_stage.AVAILABLE_PRIORITIES,
        index=True,
        default=fsm_stage.AVAILABLE_PRIORITIES[0][0],
        help="Order priority (Low/Normal/High/Urgent). Affects scheduling buffers and "
        "dispatcher sorting.",
    )
    tag_ids = fields.Many2many(
        "fsm.tag",
        "fsm_order_tag_rel",
        "fsm_order_id",
        "tag_id",
        string="Tags",
        help="Classify and analyze your orders",
    )
    color = fields.Integer("Color Index", default=0)
    team_id = fields.Many2one(
        "fsm.team",
        string="Team",
        compute="_compute_team_id",
        precompute=True,
        store=True,
        readonly=False,
        index=True,
        required=True,
        tracking=True,
        help="Field Service team responsible for executing this order.",
    )

    # Request
    name = fields.Char(
        required=True,
        index=True,
        copy=False,
        default=lambda self: self.env._("New"),
    )

    location_id = fields.Many2one(
        "fsm.location",
        string="Location",
        index=True,
        required=True,
        help="Where the service will be performed.",
    )
    location_directions = fields.Char(
        compute="_compute_location_directions",
        precompute=True,
        store=True,
        readonly=False,
    )
    request_early = fields.Datetime(
        string="Earliest Request Date",
        default=lambda self: self._default_request_early(),
        help="Customer-stated earliest preferred date.",
    )
    color = fields.Integer("Color Index")
    company_id = fields.Many2one(
        "res.company",
        string="Company",
        required=True,
        index=True,
        default=lambda self: self.env.company,
        help="Company related to this order",
    )

    # Signature
    signed_by = fields.Char(
        copy=False,
        readonly=True,
        help="Name of the person who signed the work order, entered in the Sign "
        "dialog. The Sign button appears when the order's stage requires a customer "
        "signature; signing again replaces the name.",
    )
    signed_on = fields.Datetime(
        copy=False,
        readonly=True,
        help="Date and time the work order was signed, filled in automatically by the "
        "Sign dialog. Signing again overwrites it with the new moment.",
    )
    signature = fields.Image(
        copy=False,
        max_width=1024,
        max_height=1024,
        readonly=True,
        help="The customer's signature as drawn in the Sign dialog, for example on "
        "the fitter's tablet when the job is handed over. It is also posted in the "
        "chatter as an attachment; signing again replaces it.",
    )
    require_signature = fields.Boolean(related="stage_id.require_signature")

    def _calc_request_late(self, vals):
        if vals.get("request_early", False):
            early = fields.Datetime.from_string(vals.get("request_early"))
        else:
            early = datetime.now()

        if vals.get("priority") == "0":
            vals["request_late"] = early + timedelta(
                hours=self.env.company.fsm_order_request_late_lowest
            )
        elif vals.get("priority") == "1":
            vals["request_late"] = early + timedelta(
                hours=self.env.company.fsm_order_request_late_low
            )
        elif vals.get("priority") == "2":
            vals["request_late"] = early + timedelta(
                hours=self.env.company.fsm_order_request_late_medium
            )
        elif vals.get("priority") == "3":
            vals["request_late"] = early + timedelta(
                hours=self.env.company.fsm_order_request_late_high
            )
        return vals

    request_late = fields.Datetime(
        string="Latest Request Date",
        help="Customer-stated latest acceptable date — hard deadline.",
    )
    description = fields.Html(
        compute="_compute_description",
        precompute=True,
        store=True,
        readonly=False,
        help="Customer-facing description of the work requested.",
    )

    person_ids = fields.Many2many(
        "fsm.person",
        string="Field Service Workers",
        help="Workers requested for this job besides the one in Assigned To, for "
        "example a second fitter for a heavy bathtub. The list opens filtered on "
        "workers linked to the order's location. Users who may only see their own "
        "orders also see orders where they are listed here.",
    )

    # Planning
    person_id = fields.Many2one(
        "fsm.person",
        string="Assigned To",
        index=True,
        help="Worker assigned to this order.",
    )
    person_phone = fields.Char(related="person_id.phone", string="Worker Phone")
    scheduled_date_start = fields.Datetime(
        string="Scheduled Start (ETA)",
        help="When this service is planned to begin. Drives day-route slotting and "
        "worker calendar entries.",
    )
    scheduled_duration = fields.Float(help="Scheduled duration of the work in hours")
    scheduled_date_end = fields.Datetime(
        string="Scheduled End",
        help="Auto-computed from scheduled_date_start + scheduled_duration. Edit "
        "duration instead of this directly.",
    )
    sequence = fields.Integer(default=10)
    todo = fields.Html(
        string="Instructions",
        compute="_compute_todo",
        precompute=True,
        store=True,
        readonly=False,
        help="Pre-visit instructions / things the worker must bring or check.",
    )

    # Execution
    resolution = fields.Html(
        help="Worker's notes on what was done and the outcome.",
    )
    date_start = fields.Datetime(
        string="Actual Start",
        help="Actual start datetime, written when the worker hits 'Start' on the "
        "order.",
    )
    date_end = fields.Datetime(
        string="Actual End",
        help="Actual end datetime, written when the order is marked Completed.",
    )
    duration = fields.Float(
        string="Actual duration",
        compute="_compute_duration",
        help="Actual duration in hours",
    )
    current_date = fields.Datetime(
        default=fields.Datetime.now,
        store=True,
        help="Technical: filled with the moment the work order was created and never "
        "updated afterwards. No view, report or rule uses it.",
    )

    # Location
    territory_id = fields.Many2one(
        "res.territory",
        string="Territory",
        related="location_id.territory_id",
        store=True,
    )
    branch_id = fields.Many2one(
        "res.branch", string="Branch", related="location_id.branch_id", store=True
    )
    district_id = fields.Many2one(
        "res.district", string="District", related="location_id.district_id", store=True
    )
    region_id = fields.Many2one(
        "res.region", string="Region", related="location_id.region_id", store=True
    )

    # Fields for Geoengine Identify
    street = fields.Char(related="location_id.street")
    street2 = fields.Char(related="location_id.street2")
    zip = fields.Char(related="location_id.zip")
    city = fields.Char(related="location_id.city")
    state_name = fields.Char(related="location_id.state_id.name", string="State")
    country_name = fields.Char(related="location_id.country_id.name", string="Country")
    phone = fields.Char(related="location_id.phone", string="Location Phone")
    # mobile related field removed: res.partner.mobile dropped in saas-19.3

    stage_name = fields.Char(related="stage_id.name", string="Stage Name")
    # Field for Stage Color
    custom_color = fields.Char(related="stage_id.custom_color", string="Stage Color")

    # Template
    template_id = fields.Many2one(
        "fsm.template",
        string="Template",
        help="Order template that pre-fills activities, instructions, expected "
        "duration, etc.",
    )
    category_ids = fields.Many2many(
        "fsm.category",
        string="Categories",
        help="Skill categories the order touches. Drives worker-matching.",
    )
    equipment_ids = fields.Many2many(
        "fsm.equipment",
        string="Equipments",
        compute="_compute_equipment_ids",
        precompute=True,
        store=True,
        readonly=False,
    )
    type = fields.Many2one(
        "fsm.order.type",
        help="Order type (e.g. Installation / Repair / Inspection / Maintenance). "
        "Drives templating.",
    )

    internal_type = fields.Selection(related="type.internal_type")

    @api.depends("company_id")
    def _compute_equipment_ids(self):
        for rec in self:
            # Clear equipments that no longer match the order company
            to_remove = rec.equipment_ids.filtered(
                lambda equipment, rec=rec: equipment.company_id != rec.company_id
            )
            if to_remove:
                rec.equipment_ids = [
                    Command.unlink(equipment.id) for equipment in to_remove
                ]
            # If we have no equipments, auto populate if needed
            if (
                rec.company_id.auto_populate_equipments_on_order
                and not rec.equipment_ids
            ):
                rec.equipment_ids = self.env["fsm.equipment"].search(
                    [
                        ("current_location_id", "=", rec.location_id.id),
                        ("company_id", "=", rec.company_id.id),
                    ]
                )

    @api.depends("location_id")
    def _compute_location_directions(self):
        for rec in self:
            rec.location_directions = rec.location_id.complete_direction

    @api.depends("template_id")
    def _compute_todo(self):
        for rec in self:
            if rec.template_id:
                rec.todo = rec.template_id.instructions

    @api.depends("equipment_ids", "type")
    def _compute_description(self):
        for rec in self:
            if rec.description:
                continue
            rec.description = Markup("<separator />").join(
                equipment.notes for equipment in rec.equipment_ids if equipment.notes
            )

    @api.model
    def _read_group_stage_ids(self, stages, domain, order=None):
        search_domain = [("stage_type", "=", "order")]
        if self.env.context.get("default_team_id"):
            search_domain = [
                "&",
                ("team_ids", "in", self.env.context["default_team_id"]),
            ] + search_domain
        return stages.search(search_domain, order=order)

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get("name", self.env._("New")) == self.env._("New"):
                vals["name"] = self.env["ir.sequence"].next_by_code(
                    "fsm.order"
                ) or self.env._("New")
            self._calc_scheduled_dates(vals)
            if not vals.get("request_late"):
                vals = self._calc_request_late(vals)
        return super().create(vals_list)

    def _may_complete_by_write(self):
        flag = self.env.context.get("bypass_order_completed_stage")
        return flag is _COMPLETING or (flag is True and not http.request)

    def write(self, vals):
        if (
            (stage_id := vals.get("stage_id"))
            and stage_id == self.env.ref("fieldservice.fsm_stage_completed").id
            and not self._may_complete_by_write()
        ):
            raise UserError(
                self.env._(
                    "Complete an order with its Complete button. Moving it to "
                    "Completed on the board or in the status bar would skip the "
                    "checks that run on completion (required activities, stock "
                    "transfers)."
                )
            )
        if len(self) > 1 and any(key in vals for key in SCHEDULE_FIELDS):
            # The part of the schedule that is not written (end, start or
            # duration) comes from each order's own values, so a schedule
            # written on several orders at once (a list's mass edit) is worked
            # out and written order by order.
            for order in self:
                order_vals = dict(vals)
                order._calc_scheduled_dates(order_vals)
                super(FSMOrder, order).write(order_vals)
            return True
        self._calc_scheduled_dates(vals)
        res = super().write(vals)
        return res

    def can_unlink(self):
        """:return True if the order can be deleted, False otherwise"""
        return self.stage_id == self._default_stage_id()

    @api.ondelete(at_uninstall=False)
    def _unlink_except_not_new(self):
        # E8140: raise from an ondelete hook, not from unlink() itself; same
        # rule (only orders still in the default stage), skipped on uninstall.
        if blocked := self.filtered(lambda order: not order.can_unlink()):
            raise ValidationError(
                self.env._(
                    "Only an order still in its first stage can be deleted; "
                    "%(orders)s already moved on. Cancel it instead.",
                    orders=", ".join(blocked.mapped("name")),
                )
            )

    def _calc_scheduled_dates(self, vals):
        """Calculate scheduled dates and duration"""

        if (
            vals.get("scheduled_duration") is not None
            or vals.get("scheduled_date_start")
            or vals.get("scheduled_date_end")
        ):
            if vals.get("scheduled_date_start") and vals.get("scheduled_date_end"):
                new_date_start = fields.Datetime.from_string(
                    vals.get("scheduled_date_start", False)
                )
                new_date_end = fields.Datetime.from_string(
                    vals.get("scheduled_date_end", False)
                )
                hours = new_date_end.replace(second=0) - new_date_start.replace(
                    second=0
                )
                hrs = hours.total_seconds() / 3600
                vals["scheduled_duration"] = float(hrs)

            elif vals.get("scheduled_date_end"):
                hrs = (
                    vals.get("scheduled_duration", False)
                    or self.scheduled_duration
                    or 0
                )
                date_to_with_delta = fields.Datetime.from_string(
                    vals.get("scheduled_date_end", False)
                ) - timedelta(hours=hrs)
                vals["scheduled_date_start"] = fields.Datetime.to_string(
                    date_to_with_delta
                )

            elif (
                vals.get("scheduled_duration", False) is not None
                and vals.get("scheduled_date_start", self.scheduled_date_start)
                and (
                    self.scheduled_date_start != vals.get("scheduled_date_start", False)
                )
            ):
                # a start written without a duration keeps the order's own
                # duration: the end used to land on the start itself
                hours = vals.get("scheduled_duration", self.scheduled_duration) or 0
                start_date_val = vals.get(
                    "scheduled_date_start", self.scheduled_date_start
                )
                start_date = fields.Datetime.from_string(start_date_val)
                date_to_with_delta = start_date + timedelta(hours=hours)
                vals["scheduled_date_end"] = fields.Datetime.to_string(
                    date_to_with_delta
                )
        elif vals.get("scheduled_date_start") is not None:
            vals["scheduled_date_end"] = False

    def action_complete(self):
        return self.with_context(bypass_order_completed_stage=_COMPLETING).write(
            {
                "stage_id": self.env.ref("fieldservice.fsm_stage_completed").id,
            }
        )

    def action_cancel(self):
        return self.write(
            {"stage_id": self.env.ref("fieldservice.fsm_stage_cancelled").id}
        )

    @api.onchange("scheduled_date_end")
    def onchange_scheduled_date_end(self):
        if self.scheduled_date_end:
            date_to_with_delta = fields.Datetime.from_string(
                self.scheduled_date_end
            ) - timedelta(hours=self.scheduled_duration)
            self.date_start = fields.Datetime.to_string(date_to_with_delta)

    @api.onchange("scheduled_date_start", "scheduled_duration")
    def onchange_scheduled_duration(self):
        if self.scheduled_duration and self.scheduled_date_start:
            date_to_with_delta = fields.Datetime.from_string(
                self.scheduled_date_start
            ) + timedelta(hours=self.scheduled_duration)
            self.scheduled_date_end = fields.Datetime.to_string(date_to_with_delta)
        else:
            self.scheduled_date_end = self.scheduled_date_start

    @api.onchange("template_id")
    def _onchange_template_id(self):
        if self.template_id:
            self.category_ids = self.template_id.category_ids
            self.scheduled_duration = self.template_id.duration
            if self.template_id.type_id:
                self.type = self.template_id.type_id
            if self.template_id.team_id:
                self.team_id = self.template_id.team_id

    def _get_location_directions(self, location_id):  # pragma: no cover
        # TODO(migration): Remove this method
        warnings.warn(
            "Deprecated fsm.order._get_location_directions(), "
            "use location.complete_direction instead.",
            DeprecationWarning,
            stacklevel=2,
        )
        return location_id.complete_direction

    def _check_day_refuses_holiday(self):
        """Whether check_day refuses this order when a holiday lies within its
        scheduled dates.

        True unless the order's company allows orders on holidays (Field
        Service settings, OCA 96be09158): such an order cannot be saved. A
        module that lets orders be planned across a holiday on purpose (and
        warns instead) returns False rather than replacing check_day, so the
        constraint stays declared and the change of rule is made in one
        visible place.
        """
        self.ensure_one()
        return not self.company_id.fsm_order_allow_schedule_on_leave

    @api.constrains("scheduled_date_start", "company_id")
    def check_day(self):
        for rec in self:
            if not rec.scheduled_date_start or not rec._check_day_refuses_holiday():
                continue

            holidays = self.env["resource.calendar.leaves"].search(
                [
                    ("date_from", ">=", rec.scheduled_date_start),
                    ("date_to", "<=", rec.scheduled_date_end),
                ]
            )
            if holidays:
                # Was _(f"...") — an f-string is never found in the catalogue,
                # so this message could not be translated.
                raise ValidationError(
                    self.env._(
                        "Order %(order)s starts on %(date)s, which is a holiday "
                        "(%(holiday)s). Pick another start date, or remove the "
                        "day from the holidays of the working-hours calendar.",
                        order=rec.name,
                        date=rec.scheduled_date_start.date(),
                        holiday=holidays[0].name,
                    )
                )
