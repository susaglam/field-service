# Copyright 2026 Binhex
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
import logging
from datetime import UTC, timedelta

from odoo import fields, http
from odoo.exceptions import ValidationError
from odoo.http import request
from odoo.tools import format_date

_logger = logging.getLogger(__name__)


class FSMAppointmentController(http.Controller):
    # csrf=False on the POST routes: the access token in the link is what
    # authorises the customer, not a session, and a forged form would need
    # that token too.

    def _get_order(self, order_id, access_token):
        """Return the order (sudo) if the token grants access, else False.

        The pages speak the customer's language, the one their e-mail was
        written in, whatever the browser asks for.
        """
        order = request.env["fsm.order"].sudo().browse(order_id).exists()
        if not order or not order._check_appointment_access(access_token):
            return False
        lang = order.location_id.partner_id.lang
        if lang:
            request.update_context(lang=lang)
            order = order.with_context(lang=lang)
        return order

    def _page_values(self, order, access_token, **values):
        return {
            "order": order,
            "access_token": access_token,
            "tz_name": order._get_appointment_tz().key,
            **values,
        }

    def _render_invalid(self):
        company = request.env.company
        return request.render(
            "fieldservice_appointment_confirmation.appointment_invalid",
            {"company": company},
        )

    @http.route(
        "/fieldservice/appointment/<int:order_id>/confirm",
        type="http",
        auth="public",
        methods=["GET"],
        website=True,
    )
    def appointment_confirm_page(self, order_id, access_token=None, **kw):
        order = self._get_order(order_id, access_token)
        if not order:
            return self._render_invalid()
        if order._is_appointment_past() and order.appointment_state != "confirmed":
            return request.redirect(order._get_appointment_url("reschedule"))
        return request.render(
            "fieldservice_appointment_confirmation.appointment_confirm_page",
            self._page_values(order, access_token),
        )

    @http.route(
        "/fieldservice/appointment/<int:order_id>/confirm",
        type="http",
        auth="public",
        methods=["POST"],
        website=True,
        csrf=False,
    )
    def appointment_confirm_submit(self, order_id, access_token=None, **post):
        order = self._get_order(order_id, access_token)
        if not order:
            return self._render_invalid()
        if order._is_appointment_past() and order.appointment_state != "confirmed":
            return request.redirect(order._get_appointment_url("reschedule"))
        if order.appointment_state != "confirmed":
            order.confirm_appointment(confirmed_by=post.get("confirmed_by") or None)
        return request.render(
            "fieldservice_appointment_confirmation.appointment_confirmed",
            self._page_values(order, access_token),
        )

    @http.route(
        "/fieldservice/appointment/<int:order_id>/reschedule",
        type="http",
        auth="public",
        methods=["GET"],
        website=True,
    )
    def appointment_reschedule_page(self, order_id, access_token=None, **kw):
        order = self._get_order(order_id, access_token)
        if not order:
            return self._render_invalid()
        date_from = fields.Datetime.now()
        date_to = date_from + timedelta(days=order._get_reschedule_window_days())
        slots = order._get_worker_available_slots(date_from, date_to)
        tz = order._get_appointment_tz()
        slots_by_day = {}
        for slot in slots:
            local = slot.replace(tzinfo=UTC).astimezone(tz)
            # The day as the customer reads it ("Monday 12 January").
            day = format_date(order.env, local.date(), date_format="EEEE d MMMM")
            slots_by_day.setdefault(day, []).append(
                {
                    "value": slot.strftime("%Y-%m-%d %H:%M:%S"),
                    "label": local.strftime("%H:%M"),
                }
            )
        return request.render(
            "fieldservice_appointment_confirmation.appointment_reschedule_page",
            self._page_values(
                order,
                access_token,
                slots_by_day=slots_by_day,
                appointment_past=order._is_appointment_past(),
            ),
        )

    @http.route(
        "/fieldservice/appointment/<int:order_id>/reschedule",
        type="http",
        auth="public",
        methods=["POST"],
        website=True,
        csrf=False,
    )
    def appointment_reschedule_submit(self, order_id, access_token=None, **post):
        order = self._get_order(order_id, access_token)
        if not order:
            return self._render_invalid()
        slot = post.get("slot")
        if not slot:
            return request.redirect(order._get_appointment_url("reschedule"))
        try:
            new_start = fields.Datetime.to_datetime(slot)
            order.reschedule_appointment(new_start)
        except Exception as error:  # noqa: BLE001 - a friendly page on any failure
            if not isinstance(error, ValidationError | ValueError):
                # A taken or garbled slot is the customer's; anything else is ours.
                _logger.exception(
                    "Rescheduling field service order %s failed", order.id
                )
            # Nothing half-written: the order keeps its date.
            request.env.cr.rollback()
            return request.render(
                "fieldservice_appointment_confirmation.appointment_reschedule_page",
                self._page_values(order, access_token, slots_by_day={}, error=True),
            )
        return request.render(
            "fieldservice_appointment_confirmation.appointment_rescheduled",
            self._page_values(order, access_token),
        )

    @http.route(
        "/fieldservice/appointment/<int:order_id>/ics",
        type="http",
        auth="public",
        methods=["GET"],
        website=True,
    )
    def appointment_ics(self, order_id, access_token=None, **kw):
        order = self._get_order(order_id, access_token)
        if not order:
            return self._render_invalid()
        content = order._get_appointment_ics()
        filename = f"appointment-{order.name or order.id}.ics"
        return request.make_response(
            content,
            headers=[
                ("Content-Type", "text/calendar; charset=utf-8"),
                ("Content-Disposition", f"attachment; filename={filename}"),
            ],
        )
