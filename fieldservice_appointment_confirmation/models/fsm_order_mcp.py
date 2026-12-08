# Copyright 2026 badkamertien
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
"""MCP / @ai_tool surface for the appointment confirmation of fsm.order.

Thin JSON wrappers around the module's own methods, for a dispatcher's AI
assistant: read where a confirmation stands, list the worker's free slots,
record a confirmation given by phone, and move a visit to a free slot.
"""

from datetime import timedelta

from odoo import fields, models
from odoo.exceptions import UserError, ValidationError

try:
    from odoo.addons.cs_mcp_bridge.tools import ai_tool
except ImportError:
    # No-op fallback when cs_mcp_bridge is not installed.
    # AI/MCP surface unavailable; methods stay normal callable Python.
    def ai_tool(**_kwargs):
        def _decorator(fn):
            return fn

        return _decorator


class FsmOrderAppointmentMcp(models.Model):
    _inherit = "fsm.order"

    def _mcp_appointment_payload(self):
        self.ensure_one()
        return {
            "id": self.id,
            "name": self.name,
            "appointment_state": self.appointment_state,
            "appointment_state_label": self.appointment_state_label,
            "scheduled_date_start": (
                self.scheduled_date_start.isoformat()
                if self.scheduled_date_start
                else None
            ),
            "confirmed_on": (
                self.appointment_confirmed_date.isoformat()
                if self.appointment_confirmed_date
                else None
            ),
            "confirmed_by": self.appointment_confirmed_by or None,
            "reschedule_count": self.appointment_reschedule_count,
            "can_request_confirmation": self.can_request_confirmation,
        }

    @ai_tool(
        name="fsm_appointment.status",
        description=(
            "Where the customer's confirmation of a field service order stands: "
            "status (pending, requested, confirmed), when and by whom it was "
            "confirmed, how often it was moved, and whether a request can be sent."
        ),
        input_schema={
            "type": "object",
            "properties": {"order_id": {"type": "integer"}},
            "required": ["order_id"],
        },
        risk="low",
    )
    def action_mcp_appointment_status(self, order_id):
        order = self.browse(order_id).exists()
        if not order:
            return {"error": f"Order {order_id} not found"}
        return order._mcp_appointment_payload()

    @ai_tool(
        name="fsm_appointment.free_slots",
        description=(
            "Start times (UTC, ISO) at which the order's assigned worker is free "
            "for the whole visit, from now over the given number of days "
            "(default: the reschedule window of the settings)."
        ),
        input_schema={
            "type": "object",
            "properties": {
                "order_id": {"type": "integer"},
                "days": {"type": "integer"},
            },
            "required": ["order_id"],
        },
        risk="low",
    )
    def action_mcp_appointment_free_slots(self, order_id, days=None):
        order = self.browse(order_id).exists()
        if not order:
            return {"error": f"Order {order_id} not found"}
        if not order.person_id:
            return {"error": f"Order {order.name} has no assigned worker"}
        now = fields.Datetime.now()
        days = days or order._get_reschedule_window_days()
        slots = order._get_worker_available_slots(now, now + timedelta(days=days))
        return {"id": order.id, "slots": [slot.isoformat() for slot in slots]}

    @ai_tool(
        name="fsm_appointment.confirm",
        description=(
            "Record that the customer confirmed the visit, for example by "
            "phone. The followers and the assigned worker are notified."
        ),
        input_schema={
            "type": "object",
            "properties": {
                "order_id": {"type": "integer"},
                "confirmed_by": {"type": "string"},
            },
            "required": ["order_id"],
        },
        risk="medium",
    )
    def action_mcp_appointment_confirm(self, order_id, confirmed_by=None):
        order = self.browse(order_id).exists()
        if not order:
            return {"error": f"Order {order_id} not found"}
        try:
            order.confirm_appointment(confirmed_by=confirmed_by)
        except UserError as error:
            return {"error": str(error)}
        return order._mcp_appointment_payload()

    @ai_tool(
        name="fsm_appointment.reschedule",
        description=(
            "Move the visit to a new start (UTC, ISO, one of free_slots) and "
            "mark it confirmed; the customer gets the rescheduled e-mail."
        ),
        input_schema={
            "type": "object",
            "properties": {
                "order_id": {"type": "integer"},
                "new_start": {"type": "string"},
            },
            "required": ["order_id", "new_start"],
        },
        risk="medium",
    )
    def action_mcp_appointment_reschedule(self, order_id, new_start):
        order = self.browse(order_id).exists()
        if not order:
            return {"error": f"Order {order_id} not found"}
        try:
            start = fields.Datetime.to_datetime(new_start.replace("T", " ")[:19])
            order.reschedule_appointment(start)
        except (UserError, ValidationError, ValueError) as error:
            return {"error": str(error)}
        return order._mcp_appointment_payload()
