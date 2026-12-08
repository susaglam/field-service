# Copyright 2024 Camptocamp SA
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl.html).

from odoo.tests.common import RecordCapturer, TransactionCase


class TestFSMOrderRunAction(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.Order = cls.env["fsm.order"]
        cls.Tag = cls.env["fsm.tag"]
        cls.test_location = cls.env.ref("fieldservice.test_location")
        cls.stage1 = cls.env.ref("fieldservice.fsm_stage_completed")
        cls.stage2 = cls.env.ref("fieldservice.fsm_stage_cancelled")
        cls.location_1 = cls.env.ref("fieldservice.location_1")
        cls.create_action = cls.env["ir.actions.server"].create(
            {
                # on fsm.order: Odoo 20 runs a server action only on records
                # of its own model; on fsm.tag it created no tag any more
                "model_id": cls.env["ir.model"]._get_id("fsm.order"),
                "crud_model_id": cls.env["ir.model"]._get_id("fsm.tag"),
                "name": "Create new tag",
                "value": "New test tag",
                "state": "object_create",
            }
        )
        cls.stage2.action_id = cls.create_action

    def test_fsm_order_run_action(self):
        order = self.Order.create(
            {
                "location_id": self.test_location.id,
                "stage_id": self.stage1.id,
            }
        )
        self.assertFalse(self.Tag.search([("name", "=", "New test tag")]).exists())
        with RecordCapturer(self.Tag, []) as capture:
            order.write({"stage_id": self.stage2.id})
        tag = capture.records
        self.assertEqual(1, len(tag))
        self.assertEqual("New test tag", tag.name)

    def test_stage_server_action_ignores_stale_active_ids(self):
        """The stage's action runs on the order whose stage changed, not on
        the records a caller left in active_ids (e.g. "Create FSM Order" from
        another record)."""
        self.stage2.action_id = self.env["ir.actions.server"].create(
            {
                "name": "Post on the FSM order",
                "model_id": self.env["ir.model"]._get_id("fsm.order"),
                "state": "code",
                "code": "records.message_post(body='Stage action executed')",
            }
        )
        other_order = self.Order.create({"location_id": self.test_location.id})
        order = self.Order.create(
            {"location_id": self.test_location.id, "stage_id": self.stage1.id}
        )
        order.with_context(active_ids=other_order.ids).write(
            {"stage_id": self.stage2.id}
        )
        messages = self.env["mail.message"].search(
            [("model", "=", "fsm.order"), ("body", "ilike", "Stage action executed")]
        )
        self.assertEqual(messages.mapped("res_id"), order.ids)
