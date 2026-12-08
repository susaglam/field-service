# Copyright (C) 2019 Open Source Integrators
# Copyright (C) 2019 Serpent consulting Services
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
from datetime import datetime

from odoo import api, fields, models
from odoo.exceptions import ValidationError
from odoo.tools import DEFAULT_SERVER_DATE_FORMAT


class FSMRouteDayRoute(models.Model):
    _name = "fsm.route.dayroute"
    _description = "Field Service Route Dayroute"

    name = fields.Char(
        required=True, copy=False, default=lambda self: self.env._("New")
    )
    person_id = fields.Many2one(
        comodel_name="fsm.person",
        string="Person",
        compute="_compute_person_id",
        store=True,
        readonly=False,
    )
    route_id = fields.Many2one(
        comodel_name="fsm.route",
        string="Route",
        help="Route driven on this day. Its worker becomes the day route's person, "
        "its weekdays decide which dates are allowed and its Maximum Orders caps how "
        "many orders fit. Only orders at locations on this route can be added.",
    )
    date = fields.Date(
        required=True,
        help="Day on which this route is driven; it must fall on one of the route's "
        "weekdays. Orders of the same worker scheduled to start on this date join "
        "this day route, and the planned start is set to 08:00 on this day.",
    )
    team_id = fields.Many2one(
        comodel_name="fsm.team",
        string="Team",
        default=lambda self: self._default_team_id(),
        help="Field service team this day route belongs to, for grouping and "
        "filtering. A new day route takes the first team of your company by sequence; "
        "without any team, a day route cannot be created.",
    )
    stage_id = fields.Many2one(
        comodel_name="fsm.stage",
        string="Stage",
        domain="[('stage_type', '=', 'route')]",
        index=True,
        copy=False,
        default=lambda self: self._default_stage_id(),
        help="Progress of the day route, chosen from stages of type Route (by default "
        "New and Closed); new day routes start in the default route stage. With route "
        "accounting installed, moving it to a closed stage books any cash shortfall "
        "of the day to the worker.",
    )
    longitude = fields.Float(
        help="East-west coordinate of the day route's position, in decimal degrees "
        "(Utrecht is about 5.12). Entered by hand for reference: no module in this "
        "installation fills it in or uses it."
    )
    latitude = fields.Float(
        help="North-south coordinate of the day route's position, in decimal degrees "
        "(Utrecht is about 52.09). Entered by hand for reference: no module in this "
        "installation fills it in or uses it."
    )
    last_location_id = fields.Many2one(
        comodel_name="fsm.location",
        string="Last Location",
        help="Location the worker visited last on this day route, for following the "
        "day. Filled in by hand: Odoo does not update it when orders are completed.",
    )
    date_start_planned = fields.Datetime(
        string="Planned Start Time",
        compute="_compute_date_start_planned",
        store=True,
        readonly=False,
    )
    start_location_id = fields.Many2one(
        comodel_name="fsm.location",
        string="Start Location",
        help="Where this day route begins, e.g. your warehouse or the fitter's home. "
        "For reference when planning: Odoo does not use it to sort the stops or "
        "calculate travel time.",
    )
    end_location_id = fields.Many2one(
        comodel_name="fsm.location",
        string="End Location",
        help="Where this day route ends, e.g. back at the warehouse. For reference "
        "when planning: Odoo does not use it to sort the stops or calculate travel "
        "time.",
    )
    work_time = fields.Float(
        string="Time before overtime (in hours)",
        default=8.0,
        help="Normal working hours on this day route before overtime starts, e.g. 8 "
        "for a regular day. For reference only: Odoo does not add up the orders' "
        "durations or warn when they exceed it.",
    )
    max_allow_time = fields.Float(
        string="Maximal Allowable Time (in hours)",
        default=10.0,
        help="Most hours this day route may take, overtime included, e.g. 10. For "
        "reference only: Odoo does not check the orders against it.",
    )
    order_ids = fields.One2many(
        comodel_name="fsm.order",
        inverse_name="dayroute_id",
        string="Orders",
        help="Orders driven on this day route. Orders join automatically when they "
        "have the same worker and date; you can also add orders at locations on this "
        "route that are not on another day route yet. Their number may not exceed the "
        "route's Maximum Orders.",
    )
    order_count = fields.Integer(
        compute="_compute_order_count", string="Number of Orders", store=True
    )
    order_remaining = fields.Integer(
        compute="_compute_order_count", string="Available Capacity", store=True
    )
    max_order = fields.Integer(
        related="route_id.max_order",
        string="Maximum Capacity",
        store=True,
        help="How many orders this day route may hold, taken from its route's "
        "Maximum Orders; 0 means no limit.",
    )

    def _default_team_id(self):
        teams = self.env["fsm.team"].search(
            [("company_id", "in", (self.env.user.company_id.id, False))],
            order="sequence asc",
            limit=1,
        )
        if teams:
            return teams
        else:
            raise ValidationError(
                self.env._(
                    "There is no field service team for this company yet, and every "
                    "order needs one. Create a team under Field Service > "
                    "Configuration > Teams."
                )
            )

    def _default_stage_id(self):
        return self.env["fsm.stage"].search(
            [("stage_type", "=", "route"), ("is_default", "=", True)], limit=1
        )

    # max_order too: raising a route's maximum left its full day routes at
    # Available Capacity 0, so the next order opened a second day route
    @api.depends("route_id", "order_ids", "max_order")
    def _compute_order_count(self):
        for rec in self:
            rec.order_count = len(rec.order_ids)
            rec.order_remaining = rec.max_order - rec.order_count

    @api.depends("route_id", "route_id.fsm_person_id")
    def _compute_person_id(self):
        for rec in self:
            if not rec.route_id.fsm_person_id:
                rec.person_id = None
                continue

            rec.person_id = rec.route_id.fsm_person_id

    @api.depends("date")
    def _compute_date_start_planned(self):
        for rec in self:
            if not rec.date:
                rec.date_start_planned = None
                continue

            # TODO: Use the worker timezone and working schedule
            rec.date_start_planned = datetime.combine(
                rec.date, datetime.strptime("8:00:00", "%H:%M:%S").time()
            )

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get("name", self.env._("New")) == self.env._("New"):
                vals["name"] = self.env["ir.sequence"].next_by_code(
                    "fsm.route.dayroute"
                ) or self.env._("New")
            if not vals.get("date_start_planned", False) and vals.get("date", False):
                # TODO: Use the worker timezone and working schedule
                date = vals.get("date")
                if isinstance(vals.get("date"), str):
                    date = datetime.strptime(
                        vals.get("date"), DEFAULT_SERVER_DATE_FORMAT
                    ).date()
                vals.update(
                    {
                        "date_start_planned": datetime.combine(
                            date, datetime.strptime("8:00:00", "%H:%M:%S").time()
                        )
                    }
                )
        return super().create(vals_list)

    @api.constrains("date", "route_id")
    def check_day(self):
        for rec in self:
            if rec.date and rec.route_id:
                # Get the day of the week: Monday -> 0, Sunday -> 6
                day_index = rec.date.weekday()
                day = self.env.ref("fieldservice_route.fsm_route_day_" + str(day_index))
                if day.id not in rec.route_id.day_ids.ids:
                    raise ValidationError(
                        self.env._(
                            "Route %(route_name)s does not run on %(name)s. Pick a "
                            "date on one of its days, or add %(name)s to the route's "
                            "days.",
                            route_name=rec.route_id.name,
                            name=day.name,
                        )
                    )

    @api.constrains("route_id", "max_order", "order_count")
    def check_capacity(self):
        for rec in self:
            # Maximum Orders 0 means no limit (the field's default); see
            # fsm.order._get_dayroute_domain(), which reads it the same way
            if rec.route_id and rec.max_order and rec.order_count > rec.max_order:
                raise ValidationError(
                    self.env._(
                        "Day route %(dayroute)s would hold %(count)s orders; its "
                        "route allows %(max)s (Maximum Orders). Plan the order on "
                        "another day or worker, or raise the route's Maximum Orders "
                        "(0 means no limit).",
                        dayroute=rec.name,
                        count=rec.order_count,
                        max=rec.max_order,
                    )
                )

    def _is_removable(self):
        """Whether this day route, now possibly empty, may be deleted.

        A hook rather than an inline check: a module that keeps other
        records on a day route (fieldservice_route_account's cash counts)
        overrides it to keep the day route alive.
        """
        self.ensure_one()
        return not self.order_ids

    def _unlink_removable(self):
        """Delete the day routes of self that _is_removable() allows."""
        return (
            self.exists().filtered(lambda dayroute: dayroute._is_removable()).unlink()
        )
