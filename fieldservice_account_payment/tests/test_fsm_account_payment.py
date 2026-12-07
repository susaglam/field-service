# Copyright (C) 2019 Open Source Integrators
# Copyright (C) 2019 Serpent consulting Services
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html)
from odoo import Command, fields
from odoo.tests import tagged

from odoo.addons.fieldservice_account.tests.test_fsm_account import FSMAccountCase


@tagged("-at_install", "post_install")
class FSMAccountPaymentCase(FSMAccountCase):
    def setUp(self):
        # FSMAccountCase builds its fixtures per test (setUp), so this must too
        super().setUp()

        self.register_payments_model = self.env[
            "account.payment.register"
        ].with_context(active_model="account.move")
        self.payment_model = self.env["account.payment"]

        self.company = self.env.user.company_id

        self.bank_journal = (
            self.env["account.journal"]
            .search(
                [("company_id", "=", self.company.id), ("type", "=", "bank")], limit=1
            )
            .ensure_one()
        )
        self.inbound_payment_method_line = (
            self.bank_journal.inbound_payment_method_line_ids[0]
        )

        self.test_invoice.invoice_line_ids.update({"tax_ids": [Command.clear()]})
        self.test_invoice.action_post()

    def test_fsm_account_payment(self):
        ctx = {
            "active_model": "account.move",
            "active_id": self.test_invoice.id,
            "active_ids": self.test_invoice.ids,
        }
        register_payments = self.register_payments_model.with_context(**ctx).create(
            {
                "payment_date": fields.Date.today(),
                "journal_id": self.bank_journal.id,
                "payment_method_line_id": self.inbound_payment_method_line.id,
            }
        )
        order = self.test_order
        register_payment_action = register_payments.action_create_payments()
        payment = self.payment_model.browse(register_payment_action.get("res_id"))
        test_order = self.test_order.id
        payment.fsm_order_ids = [Command.set(self.test_order.ids)]
        payment_copy = payment.copy()
        self.assertNotEqual(payment.fsm_order_ids, payment_copy.fsm_order_ids)
        self.test_invoice.fsm_order_ids = [Command.set(self.test_order.ids)]
        order.payment_ids = [Command.set(payment.ids)]
        payment.action_view_fsm_orders()
        order.action_view_payments()
        self.assertAlmostEqual(payment.amount, 100)
        # 20.0: a payment is "paid", then "reconciled" once matched with its
        # invoice; "posted" is no longer a payment state
        self.assertIn(payment.state, ("paid", "reconciled"))
        self.assertEqual(self.test_invoice.state, "posted")
        self.assertEqual(self.test_invoice.fsm_order_ids, payment.fsm_order_ids)
        res = self.env["fsm.order"].search([("payment_ids", "in", payment.id)])
        self.assertEqual(len(res), 1)
        payment.fsm_order_ids = [Command.set([test_order, self.test_order2.id])]
        payment.action_view_fsm_orders()
        register_payment_action2 = register_payments.action_create_payments()
        payment2 = self.payment_model.browse(register_payment_action2.get("res_id"))
        order.payment_ids = [Command.set([payment.id, payment2.id])]
        order.action_view_payments()

    def test_payment_reaches_the_order_by_itself(self):
        """Registering the invoice's payment links it to the invoice's orders
        without anybody setting the link by hand. The link was computed once,
        when the payment was created, before it was matched with the invoice."""
        self.test_invoice.invoice_line_ids[:1].fsm_order_ids = [
            Command.set(self.test_order.ids)
        ]
        self.assertEqual(self.test_invoice.fsm_order_ids, self.test_order)
        ctx = {
            "active_model": "account.move",
            "active_id": self.test_invoice.id,
            "active_ids": self.test_invoice.ids,
        }
        wizard = self.register_payments_model.with_context(**ctx).create(
            {
                "payment_date": fields.Date.today(),
                "journal_id": self.bank_journal.id,
                "payment_method_line_id": self.inbound_payment_method_line.id,
            }
        )
        payment = self.payment_model.browse(
            wizard.action_create_payments().get("res_id")
        )
        self.assertEqual(payment.fsm_order_ids, self.test_order)
        self.assertIn(payment, self.test_order.payment_ids)
