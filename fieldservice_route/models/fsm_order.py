# Copyright (C) 2019 Open Source Integrators
# Copyright (C) 2019 Serpent consulting Services
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
from datetime import datetime

from odoo import api, fields, models
from odoo.tools import DEFAULT_SERVER_DATETIME_FORMAT


class FSMOrder(models.Model):
    _inherit = "fsm.order"

    dayroute_id = fields.Many2one(
        comodel_name="fsm.route.dayroute",
        string="Day Route",
        index=True,
        help="Day route this order is driven in, filled automatically: once the order "
        "has a worker and a scheduled start, it joins that worker's day route for "
        "that date if it still has room, otherwise a new day route is created.",
    )
    fsm_route_id = fields.Many2one(related="location_id.fsm_route_id", string="Route")

    person_id = fields.Many2one(
        comodel_name="fsm.person",
        string="Assigned To",
        index=True,
        compute="_compute_person_id",
        store=True,
        readonly=False,
    )

    @api.depends("fsm_route_id")
    def _compute_person_id(self):
        """An open order at a location on a route gets the route's worker.

        Only when the route has a worker, and never on a closed order: a route
        without a worker used to clear the worker somebody had assigned, and
        moving a location to another route rewrote who did every finished
        order there. An order left out keeps its worker.
        """
        for item in self:
            worker = item.fsm_route_id.fsm_person_id
            if worker and not item.is_closed:
                item.person_id = worker

    def prepare_dayroute_values(self, values):
        return {
            "person_id": values["person_id"],
            "date": values["date"],
            "route_id": values["route_id"],
        }

    def _get_dayroute_values(self, vals):
        date = False
        if vals.get("scheduled_date_start"):
            if isinstance(vals.get("scheduled_date_start"), str):
                date = datetime.strptime(
                    vals.get("scheduled_date_start"), DEFAULT_SERVER_DATETIME_FORMAT
                ).date()
            elif isinstance(vals.get("scheduled_date_start"), datetime):
                date = vals.get("scheduled_date_start").date()
        return {
            "person_id": vals.get("person_id")
            or self.person_id.id
            or self.fsm_route_id.fsm_person_id.id,
            "date": date or self.scheduled_date_start.date(),
            "route_id": vals.get("fsm_route_id") or self.fsm_route_id.id,
        }

    def _get_dayroute_domain(self, values):
        return [
            ("person_id", "=", values["person_id"]),
            ("date", "=", values["date"]),
            # a route with Maximum Orders 0 has no limit: its day route is
            # always found again (it used to be skipped, and a new day route
            # was opened for every order and every later save)
            "|",
            ("max_order", "=", 0),
            ("order_remaining", ">", 0),
        ]

    def _can_create_dayroute(self, values):
        return values["person_id"] and values["date"]

    def _manage_fsm_route(self, vals):
        dayroute_obj = self.env["fsm.route.dayroute"]
        values = self._get_dayroute_values(vals)
        domain = self._get_dayroute_domain(values)
        dayroute = dayroute_obj.search(domain, limit=1)
        if dayroute:
            vals.update({"dayroute_id": dayroute.id})
        else:
            if self._can_create_dayroute(values):
                dayroute = dayroute_obj.create(self.prepare_dayroute_values(values))
                vals.update({"dayroute_id": dayroute.id})
        return vals

    @api.model
    def _dayroute_trigger_fields(self):
        """The fields whose write re-evaluates the order's day route.

        Any other write leaves dayroute_id alone. Re-running the search on
        every write moved an order whose day route was full onto a new day
        route at an unrelated save (a stage change, the calendar link) and
        left the old one behind.
        """
        return {"person_id", "scheduled_date_start"}

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get("fsm_route_id") and vals.get("location_id"):
                location = self.env["fsm.location"].browse(vals["location_id"])
                vals.update({"fsm_route_id": location.fsm_route_id.id})
            if "person_id" not in vals and vals.get("location_id"):
                # the route's worker at creation, as the form's onchange gives
                # it: left to the stored compute, it was only worked out later,
                # and an order closed in between (same transaction) never got
                # one - the compute leaves closed orders alone - nor a day route
                location = self.env["fsm.location"].browse(vals["location_id"])
                if worker := location.fsm_route_id.fsm_person_id:
                    vals["person_id"] = worker.id

            if vals.get("person_id") and vals.get("scheduled_date_start"):
                vals = self._manage_fsm_route(vals)
        return super().create(vals_list)

    def write(self, vals):
        if not self._dayroute_trigger_fields() & vals.keys():
            return super().write(vals)
        old_dayroutes = self.dayroute_id
        for rec in self:
            # each order its own copy: one shared dict put every order of a
            # multi-record write on the day route computed for the last one
            rec_vals = dict(vals)
            unassigning = any(
                field in vals and not vals[field]
                for field in ("person_id", "scheduled_date_start")
            )
            if unassigning:
                # no worker or no date: the order is on no day route
                rec_vals["dayroute_id"] = False
            elif (rec_vals.get("person_id") or rec.person_id) and (
                rec_vals.get("scheduled_date_start") or rec.scheduled_date_start
            ):
                rec_vals = rec._manage_fsm_route(rec_vals)
            super(FSMOrder, rec).write(rec_vals)
        # only now have the orders left their old day routes: delete the
        # ones left empty (checked before the move, none ever was)
        old_dayroutes._unlink_removable()
        return True
