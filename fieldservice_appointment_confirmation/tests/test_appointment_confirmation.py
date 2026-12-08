# Copyright 2026 Binhex
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
import re

from odoo.exceptions import UserError

from .common import FieldServiceAppointmentCommon


class TestAppointmentConfirmation(FieldServiceAppointmentCommon):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.stage_closed = cls.env["fsm.stage"].create(
            {
                "name": "Done (test)",
                "stage_type": "order",
                "sequence": 9002,
                "is_closed": True,
            }
        )

    def test_prerequisites_button(self):
        self.assertTrue(self.order.can_request_confirmation)
        self.order.person_id = False
        self.assertFalse(self.order.can_request_confirmation)
        self.order.person_id = self.person
        self.location.email = False
        self.assertFalse(self.order.can_request_confirmation)

    def test_request_without_prerequisites_raises(self):
        self.order.person_id = False
        self.assertFalse(self.order.can_request_confirmation)
        with self.assertRaises(UserError):
            self.order.action_request_appointment_confirmation()

    def test_state_label(self):
        self.assertEqual(self.order.appointment_state_label, "Pending")
        self.order.appointment_state = "requested"
        self.assertEqual(self.order.appointment_state_label, "Requested")
        self.order.appointment_state = "confirmed"
        self.assertEqual(self.order.appointment_state_label, "Confirmed")

    def test_state_label_after_reschedule(self):
        self.order.write(
            {"appointment_state": "confirmed", "appointment_reschedule_count": 1}
        )
        self.assertEqual(self.order.appointment_state_label, "Confirmed (rescheduled)")

    def test_calendar_label(self):
        self.assertEqual(self.order.appointment_calendar_label, self.order.name)
        self.order.appointment_state = "confirmed"
        self.assertEqual(self.order.appointment_calendar_label, f"✅ {self.order.name}")

    def test_calendar_label_manual_write(self):
        self.order.appointment_calendar_label = "Manual label"
        self.assertEqual(self.order.appointment_calendar_label, "Manual label")

    def test_access_url(self):
        self.assertEqual(
            self.order.access_url,
            f"/fieldservice/appointment/{self.order.id}/confirm",
        )

    def _open_request_wizard(self):
        action = self.order.action_request_appointment_confirmation()
        # 20.0: Odoo's own composer, not a composer model of the module's.
        self.assertEqual(action["res_model"], "mail.compose.message")
        return (
            self.env["mail.compose.message"]
            .with_context(**action["context"])
            .create({})
        )

    def test_cancelled_request_keeps_current_link(self):
        self.order._regenerate_appointment_token()
        token = self.order.access_token
        self._open_request_wizard()
        self.assertEqual(self.order.access_token, token)
        self.assertTrue(self.order._check_appointment_access(token))

    def test_sent_request_rotates_token(self):
        self.order._regenerate_appointment_token()
        old_token = self.order.access_token
        wizard = self._open_request_wizard()
        mailed_tokens = set(re.findall(r"access_token=([\w-]+)", wizard.body))
        self.assertEqual(len(mailed_tokens), 1)
        new_token = mailed_tokens.pop()
        self.assertNotEqual(new_token, old_token)
        wizard.action_send_mail()
        self.assertEqual(self.order.access_token, new_token)
        self.assertFalse(self.order._check_appointment_access(old_token))
        self.assertTrue(self.order._check_appointment_access(new_token))

    def test_mark_requested(self):
        self.order._mark_appointment_requested()
        self.assertEqual(self.order.appointment_state, "requested")

    def test_wizard_send_marks_requested(self):
        self.assertEqual(self.order.appointment_state, "pending")
        wizard = self._open_request_wizard()
        wizard.action_send_mail()
        self.order.invalidate_recordset()
        self.assertEqual(self.order.appointment_state, "requested")

    def test_request_goes_to_the_customer(self):
        """The request is sent to the location's contact, from the template,
        with the confirmation link in its body."""
        wizard = self._open_request_wizard()
        self.assertIn(self.customer, wizard.partner_ids)
        wizard.action_send_mail()
        message = self.order.message_ids.filtered(
            lambda m: self.customer in m.partner_ids
        )
        self.assertTrue(message, "no message was sent to the customer")
        self.assertIn("/fieldservice/appointment/", str(message[0].body))

    def test_other_composers_leave_the_order_alone(self):
        """A plain e-mail from the order's chatter is not a confirmation
        request: the status and the link stay as they are."""
        self.order._regenerate_appointment_token()
        token = self.order.access_token
        composer = (
            self.env["mail.compose.message"]
            .with_context(
                default_model="fsm.order",
                default_res_ids=self.order.ids,
                default_composition_mode="comment",
            )
            .create({"body": "Just a note", "partner_ids": self.customer.ids})
        )
        composer.action_send_mail()
        self.assertEqual(self.order.appointment_state, "pending")
        self.assertEqual(self.order.access_token, token)

    def test_confirm_appointment(self):
        self.order.confirm_appointment(confirmed_by="John Customer")
        self.assertEqual(self.order.appointment_state, "confirmed")
        self.assertTrue(self.order.appointment_confirmed_date)
        self.assertEqual(self.order.appointment_confirmed_by, "John Customer")
        messages = self.order.message_ids.mapped("body")
        self.assertTrue(any("confirmed" in (m or "").lower() for m in messages))

    def test_token_access_rejected_on_closed_stage(self):
        self.order._regenerate_appointment_token()
        token = self.order.access_token
        self.assertTrue(self.order._check_appointment_access(token))
        self.order.stage_id = self.stage_closed
        self.assertFalse(self.order._check_appointment_access(token))

    def test_token_access_rejected_on_wrong_token(self):
        self.order._regenerate_appointment_token()
        self.assertFalse(self.order._check_appointment_access("wrong-token"))

    def test_token_access_rejected_without_token(self):
        self.order._regenerate_appointment_token()
        self.assertFalse(self.order._check_appointment_access(False))

    def test_token_access_rejected_without_worker(self):
        self.order._regenerate_appointment_token()
        token = self.order.access_token
        self.order.person_id = False
        self.assertFalse(self.order._check_appointment_access(token))

    def test_confirm_without_worker_raises(self):
        self.order.person_id = False
        with self.assertRaisesRegex(UserError, "worker"):
            self.order.confirm_appointment(confirmed_by="John Customer")
        self.assertEqual(self.order.appointment_state, "pending")

    def test_token_access_rejected_when_order_has_no_token(self):
        order = self._create_order(self.start)
        self.assertFalse(order.access_token)
        self.assertFalse(order._check_appointment_access("any-token"))

    def test_confirm_appointment_without_mail_template(self):
        self.env.ref(
            "fieldservice_appointment_confirmation.mail_template_appointment_confirmed"
        ).sudo().unlink()
        self.order.confirm_appointment(confirmed_by="No template")
        self.assertEqual(self.order.appointment_state, "confirmed")

    def test_ics_generation(self):
        content = self.order._get_appointment_ics()
        self.assertIn("BEGIN:VCALENDAR", content)
        self.assertIn("BEGIN:VEVENT", content)
        self.assertIn("DTSTART:", content)
        self.assertIn("DTEND:", content)
        self.assertIn("SUMMARY:", content)

    def test_mcp_tools(self):
        """The AI tools read the status, confirm and refuse what the methods
        refuse, as JSON."""
        Order = self.env["fsm.order"]
        status = Order.action_mcp_appointment_status(self.order.id)
        self.assertEqual(status["appointment_state"], "pending")
        self.assertIn("error", Order.action_mcp_appointment_status(0))
        done = Order.action_mcp_appointment_confirm(self.order.id, "By phone")
        self.assertEqual(done["appointment_state"], "confirmed")
        self.assertEqual(done["confirmed_by"], "By phone")
        other = self._create_order(self.start, person_id=False)
        self.assertIn("error", Order.action_mcp_appointment_confirm(other.id))
        self.assertIn("error", Order.action_mcp_appointment_free_slots(other.id))
        self.assertIn(
            "error", Order.action_mcp_appointment_reschedule(self.order.id, "garbage")
        )
