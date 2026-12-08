# Copyright (C) 2019 - TODAY, Open Source Integrators
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from datetime import timedelta

from freezegun import freeze_time

from odoo import fields
from odoo.exceptions import UserError, ValidationError
from odoo.tests import Form
from odoo.tests.common import TransactionCase

from odoo.addons.fieldservice.models.fsm_order import FSMOrder

TEST_IMAGE_BASE64 = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAIAAACQd1PeAAAACklEQVR4nGP4DwABAQEAGN2N9wAAAABJRU5ErkJggg=="  # noqa: E501


class TestFSMOrder(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.Order = cls.env["fsm.order"]
        cls.test_location = cls.env.ref("fieldservice.test_location")
        cls.stage1 = cls.env.ref("fieldservice.fsm_stage_completed")
        cls.stage2 = cls.env.ref("fieldservice.fsm_stage_cancelled")
        cls.init_values = {
            "stage_id": cls.env.ref("fieldservice.fsm_stage_completed").id
        }
        cls.init_values_2 = {
            "stage_id": cls.env.ref("fieldservice.fsm_stage_cancelled").id
        }
        today = fields.Datetime.today()
        start_date = today + timedelta(days=1)
        date_end = start_date.replace(hour=23, minute=59, second=59)
        cls.location_1 = cls.env.ref("fieldservice.location_1")
        cls.p_leave = cls.env["resource.calendar.leaves"].create(
            {
                "date_from": start_date,
                "date_to": date_end,
            }
        )
        cls.tag = cls.env["fsm.tag"].create({"name": "Test Tag"})
        cls.tag1 = cls.env["fsm.tag"].create(
            {"name": "Test Tag1", "parent_id": cls.tag.id}
        )
        cls.order = cls.env["fsm.order"].create(
            {
                "location_id": cls.test_location.id,
                "date_start": fields.Datetime.today(),
                "date_end": fields.Datetime.today() + timedelta(hours=10),
                "request_early": fields.Datetime.today(),
            }
        )

    def test_fsm_order_default_stage(self):
        view_id = "fieldservice.fsm_order_form"
        stage_ids = self.env["fsm.stage"].search(
            [
                ("stage_type", "=", "order"),
                ("is_default", "=", True),
                ("company_id", "in", (self.env.user.company_id.id, False)),
            ],
            order="sequence asc",
        )
        for stage in stage_ids:
            stage.unlink()
        with self.assertRaises(ValidationError):
            Form(self.Order, view=view_id)

    def test_fsm_order_default_team(self):
        """An order has no team to default to in a company without one.

        Checked in a company of its own rather than by deleting every team:
        an order's team is required, so any order that demo data of another
        installed module keeps on a team (fieldservice_portal ships one)
        makes that delete fail.
        """
        view_id = "fieldservice.fsm_order_form"
        company = self.env["res.company"].create({"name": "FSM company without team"})
        # Stages belong to a company too; give it one so only the team is missing.
        self.env["fsm.stage"].create(
            {
                "name": "New",
                "stage_type": "order",
                "is_default": True,
                "company_id": company.id,
            }
        )
        with self.assertRaisesRegex(
            ValidationError, "There is no field service team for this company"
        ):
            Form(self.Order.with_company(company), view=view_id)

    def test_fsm_order_default_team_from_location(self):
        """The default team for an order comes from its location."""
        # Arrange
        team_form = Form(self.env["fsm.team"])
        team_form.name = "Test team"
        team = team_form.save()
        location = self.test_location
        location.team_id = team
        # pre-condition
        self.assertNotEqual(team, self.Order._default_team_id())

        # Act
        order_form = Form(self.Order)
        order_form.location_id = location
        order = order_form.save()

        # Assert
        self.assertEqual(order.team_id, team)

    def test_fsm_order_create(self):
        # The holiday refusal asserted below is this module's rule. A module
        # installed alongside may turn it off (_check_day_refuses_holiday), so
        # the test pins the rule it checks instead of depending on what else
        # is installed.
        self.patch(type(self.Order), "_check_day_refuses_holiday", lambda order: True)
        priority_vs_late_days = {"0": 3, "1": 2, "2": 1, "3": 1 / 3}
        vals = {
            "location_id": self.test_location.id,
            "stage_id": self.stage1.id,
        }
        for priority, _late_days in priority_vs_late_days.items():
            vals.update({"priority": priority})
            self.env["fsm.order"].create(vals)
            vals2 = {
                "request_early": fields.Datetime.today(),
                "location_id": self.test_location.id,
                "priority": priority,
                "scheduled_date_start": fields.Datetime.today().replace(
                    hour=0, minute=0, second=0
                ),
            }
            order_vals = {
                "request_early": fields.Datetime.today(),
                "location_id": self.test_location.id,
                "priority": priority,
                "scheduled_date_start": fields.Datetime.today().replace(
                    hour=0, minute=0, second=0
                ),
            }
            self.env["fsm.order"].create(order_vals)
            order = self.env["fsm.order"].create(vals2)
            order.write(
                {
                    "scheduled_date_start": order.request_early.replace(
                        hour=0, minute=0, second=0
                    ),
                    "scheduled_date_end": order.scheduled_date_start
                    + timedelta(hours=10),
                }
            )
            with self.assertRaises(ValidationError):
                order.write(
                    {
                        "scheduled_date_start": order.request_early.replace(
                            hour=0, minute=0, second=0
                        ),
                        "scheduled_date_end": order.scheduled_date_start
                        + timedelta(hours=100),
                    }
                )
            # report
            res = self.env["ir.actions.report"]._render_qweb_text(
                "fieldservice.report_fsm_order", order.ids
            )
            self.assertRegex(str(res[0]), order.name)

    def test_fsm_order(self):
        """Test creating new workorders, and test following functions,
        - _compute_duration() in hrs
        - _compute_request_late()
        - Set scheduled_date_start using request_early w/o time
        - scheduled_date_end = scheduled_date_start + duration (hrs)
        """
        # Create an Orders
        view_id = "fieldservice.fsm_order_form"
        hours_diff = 100
        with Form(self.Order, view=view_id) as f:
            f.location_id = self.test_location
            f.date_start = fields.Datetime.today()
            f.date_end = f.date_start + timedelta(hours=hours_diff)
            f.request_early = fields.Datetime.today()
        order = f.save()
        with Form(self.Order, view=view_id) as f:
            f.location_id = self.test_location
            f.date_start = fields.Datetime.today()
            f.date_end = f.date_start + timedelta(hours=80)
            f.request_early = fields.Datetime.today()
        order2 = f.save()
        order._get_stage_color()
        view_id = "fieldservice.fsm_equipment_form_view"
        with Form(self.env["fsm.equipment"], view=view_id) as f:
            f.name = "Equipment 1"
            f.current_location_id = self.test_location
            f.location_id = self.test_location
            f.notes = "test"
            # fieldservice_equipment_stock, when installed, makes the product
            # and its serial number mandatory on this form
            if "lot_id" in self.env["fsm.equipment"]._fields:
                product = self.env["product.product"].create(
                    {
                        "name": "Equipment product",
                        "is_storable": True,
                        "tracking": "serial",
                    }
                )
                f.product_id = product
                f.lot_id = self.env["stock.lot"].create(
                    {"name": "EQ-TEST-0002", "product_id": product.id}
                )
        equipment = f.save()
        order3 = self.Order.create(
            {
                "location_id": self.test_location.id,
                "stage_id": self.stage1.id,
            }
        )
        order4 = self.Order.create(
            {
                "location_id": self.test_location.id,
                "stage_id": self.stage2.id,
            }
        )
        self.init_values2 = {}
        self.tag._compute_full_name()
        self.tag1._compute_full_name()
        config = self.env["res.config.settings"].create({})
        config.module_fieldservice_repair = True
        config._onchange_group_fsm_equipment()
        config._onchange_module_fieldservice_repair()
        order3._track_log_get_default_subtype(self.init_values)
        order4._track_log_get_default_subtype(self.init_values)
        order3._track_log_get_default_subtype(self.init_values_2)
        order4._track_log_get_default_subtype(self.init_values_2)
        order4._track_log_get_default_subtype(self.init_values2)
        order4.action_complete()
        order3.action_cancel()
        self.env.user.company_id.auto_populate_equipments_on_order = True
        self.assertEqual(order.custom_color, order.stage_id.custom_color)
        # Test _compute_duration
        self.assertEqual(order.duration, hours_diff)
        # Test request_late
        priority_vs_late_days = {"0": 3, "1": 2, "2": 1, "3": 1 / 3}
        for priority, late_days in priority_vs_late_days.items():
            order_test = self.Order.create(
                {
                    "location_id": self.test_location.id,
                    "request_early": fields.Datetime.today(),
                    "priority": priority,
                }
            )
            self.assertEqual(
                order_test.request_late, order.request_early + timedelta(days=late_days)
            )
        # Test scheduled_date_start is not automatically set
        self.assertEqual(order.scheduled_date_start, False)
        # Test scheduled_date_end = scheduled_date_start + duration (hrs)
        # Set date start
        order.scheduled_date_start = fields.Datetime.now().replace(
            hour=0, minute=0, second=0
        )

        # Set duration
        duration = 10
        order.scheduled_duration = duration
        order.onchange_scheduled_duration()
        # Check date end
        self.assertEqual(
            order.scheduled_date_end,
            order.scheduled_date_start + timedelta(hours=duration),
        )
        # Set new date end
        order.scheduled_date_end = order.scheduled_date_end.replace(
            hour=1, minute=1, second=0
        )
        order.onchange_scheduled_date_end()
        # Check date start
        self.assertEqual(
            order.scheduled_date_start,
            order.scheduled_date_end - timedelta(hours=duration),
        )
        view_id = "fieldservice.fsm_location_form_view"
        with Form(self.env["fsm.location"], view=view_id) as f:
            f.name = "Child Location"
            f.parent_id = self.test_location
        f.save()
        self.test_team = self.env["fsm.team"].create({"name": "Test Team"})
        order_type = self.env["fsm.order.type"].create(
            {"name": "Test Type", "internal_type": "fsm"}
        )
        order.type = order_type.id
        stage = self.env["fsm.stage"]
        stage.get_color_information()
        with self.assertRaises(ValidationError):
            self.stage2.custom_color = "ECF0F1"
        with self.assertRaises(ValidationError):
            stage.create(
                {
                    "name": "Test",
                    "stage_type": "order",
                    "sequence": 10,
                }
            )
        order.description = "<p>Description</p>"
        order.equipment_ids = equipment
        self.assertEqual(
            order.description, "<p>Description</p>", "Shouldn't have changed"
        )
        order.description = False
        equipment.notes = "<p>Equipment notes</p>"
        order.equipment_ids = equipment
        self.assertEqual(
            order.description,
            equipment.notes,
            "Description should be set from equipment",
        )
        order.type = False
        order.description = False
        self.location_1.direction = "Test Direction"
        order2.location_id.parent_id = self.location_1.id
        data = (
            self.env["fsm.order"]
            .with_context(**{"default_team_id": self.test_team.id})
            .with_user(self.env.user)
            ._read_group(
                [("id", "=", order.id)],
                groupby=["stage_id"],
                aggregates=["__count"],
            )
        )
        self.assertTrue(data, "It should be able to read group")
        order.can_unlink()
        order.unlink()

    def test_stage_change_order_subtype(self):
        """Completed / cancelled orders map to the subtypes followers subscribe
        to. saas-19.4 mail.thread calls _track_log_get_default_subtype; under
        its old name (_track_subtype) this override was never reached."""
        MailThread = type(self.env["mail.thread"])
        self.assertIsNot(
            type(self.Order)._track_log_get_default_subtype,
            MailThread._track_log_get_default_subtype,
        )
        order_done = self.Order.create({"location_id": self.test_location.id})
        order_void = self.Order.create({"location_id": self.test_location.id})
        order_done.action_complete()
        order_void.action_cancel()
        changed = {"stage_id": self.env.ref("fieldservice.fsm_stage_new").id}
        self.assertEqual(
            order_done._track_log_get_default_subtype(changed),
            self.env.ref("fieldservice.mt_order_completed"),
        )
        self.assertEqual(
            order_void._track_log_get_default_subtype(changed),
            self.env.ref("fieldservice.mt_order_cancelled"),
        )
        self.assertFalse(order_done._track_log_get_default_subtype({}))

    def test_order_move_to_completed(self):
        """Test move to completed

        An order can't be moved to Completed directly from Kanban or Status bar.
        Instead, it should go through the "Complete" button (action_complete).
        """
        # Can't move to completed directly
        with self.assertRaisesRegex(UserError, "Complete an order with its Complete"):
            self.order.stage_id = self.stage1
        # Instead, it should go through the "Complete" button (action_complete).
        self.order.action_complete()
        self.assertEqual(self.order.stage_id, self.stage1)

    def test_server_code_may_still_pass_the_context_key(self):
        """Outside an HTTP request (tests, crons, the shell) the historical
        bypass_order_completed_stage=True still works; over JSON-RPC it does not
        (test_ui.py)."""
        order = self.order.with_context(bypass_order_completed_stage=True)
        order.stage_id = self.stage1
        self.assertEqual(self.order.stage_id, self.stage1)

    def test_order_unlink(self):
        with self.assertRaises(ValidationError):
            order = self.Order.create(
                {
                    "location_id": self.test_location.id,
                    "stage_id": self.stage1.id,
                }
            )
            order.stage_id.stage_type = "location"
            order.can_unlink()
            order.unlink()

    def test_order_sign(self):
        order = self.Order.create(
            {
                "location_id": self.test_location.id,
                "stage_id": self.stage1.id,
            }
        )
        order.stage_id.require_signature = True
        # Frozen: signed_on is compared to now(), which otherwise flips to the
        # next second on a slow run (OCA 18.0 0bba73ff)
        with freeze_time(fields.Datetime.now()):
            Wizard = self.env["fsm.order.sign.wizard"].with_context(
                active_model=order._name, active_id=order.id
            )
            with Form(Wizard) as wizard_form:
                wizard_form.signed_by = "Test Customer"
                wizard_form.signature = TEST_IMAGE_BASE64
            wizard_form.record.action_sign()
            # Check that the signature has been updated
            self.assertEqual(order.signed_by, "Test Customer")
            self.assertEqual(order.signed_on, fields.Datetime.now())
        # The printed order shows the signature, the signer and the equipment
        # (OCA 7d3b0fece, 2b994987d)
        order.equipment_ids = self.env["fsm.equipment"].create(
            {
                "name": "Test Boiler",
                "current_location_id": self.test_location.id,
                "location_id": self.test_location.id,
            }
        )
        html = self.env["ir.actions.report"]._render_qweb_html(
            "fieldservice.report_fsm_order", order.ids
        )[0]
        self.assertIn(b"Test Customer", html)
        self.assertIn(b'id="signature"', html)
        self.assertIn(b"data:image/png;base64,", html)
        self.assertIn(b"Test Boiler", html)

    def test_report_without_signature_or_equipment(self):
        """An unsigned order without equipment prints neither section."""
        html = self.env["ir.actions.report"]._render_qweb_html(
            "fieldservice.report_fsm_order", self.order.ids
        )[0]
        self.assertNotIn(b'id="signature"', html)
        self.assertNotIn(b'id="equipment"', html)

    def test_holiday_allowed_by_company_setting(self):
        """Orders on Holidays (OCA 96be09158): off, an order whose dates contain
        a holiday is refused; on, it is saved. Turning it off again refuses the
        next move of such an order, not the orders already saved."""
        # Pin this module's rule: a module installed alongside may replace it.
        self.patch(
            type(self.Order),
            "_check_day_refuses_holiday",
            FSMOrder._check_day_refuses_holiday,
        )
        company = self.env.company
        vals = {
            "location_id": self.test_location.id,
            "scheduled_date_start": self.p_leave.date_from - timedelta(minutes=1),
            "scheduled_date_end": self.p_leave.date_to + timedelta(minutes=1),
        }
        company.fsm_order_allow_schedule_on_leave = False
        with self.assertRaisesRegex(ValidationError, "is a holiday"):
            self.Order.create(vals)
        company.fsm_order_allow_schedule_on_leave = True
        order = self.Order.create(vals)
        self.assertEqual(order.scheduled_date_start, vals["scheduled_date_start"])
        company.fsm_order_allow_schedule_on_leave = False
        with self.assertRaisesRegex(ValidationError, "is a holiday"):
            order.write(
                {
                    "scheduled_date_start": vals["scheduled_date_start"]
                    - timedelta(minutes=1),
                    "scheduled_date_end": vals["scheduled_date_end"]
                    + timedelta(minutes=1),
                }
            )

    def test_schedule_from_a_datetime_with_microseconds(self):
        """A start given by code as a Python datetime (with microseconds, as
        datetime.now() returns it) gets its end and start worked out. The
        computed date was passed back as str(), which kept the microseconds,
        and saving raised "unconverted data remains"."""
        start = fields.Datetime.now().replace(microsecond=0) + timedelta(
            days=2, microseconds=321508
        )
        order = self.Order.create(
            {
                "location_id": self.test_location.id,
                "scheduled_date_start": start,
                "scheduled_duration": 2.0,
            }
        )
        self.assertEqual(
            order.scheduled_date_end,
            start.replace(microsecond=0) + timedelta(hours=2),
        )
        end = start + timedelta(hours=5)
        order.write({"scheduled_date_end": end, "scheduled_duration": 1.0})
        self.assertEqual(
            order.scheduled_date_start, end.replace(microsecond=0) - timedelta(hours=1)
        )

    def test_write_schedule_on_several_orders(self):
        """A schedule written on several orders at once (a list's mass edit) is
        worked out per order, from each order's own duration. It raised
        "Expected singleton" before."""
        orders = self.Order.create(
            [
                {"location_id": self.test_location.id, "scheduled_duration": 2.0},
                {"location_id": self.location_1.id, "scheduled_duration": 3.0},
            ]
        )
        start = fields.Datetime.to_datetime("2030-03-04 08:00:00")
        orders.write({"scheduled_date_start": start})
        self.assertEqual(
            orders.mapped("scheduled_date_end"),
            [start + timedelta(hours=2), start + timedelta(hours=3)],
        )
        end = fields.Datetime.to_datetime("2030-03-05 17:00:00")
        orders.write({"scheduled_date_end": end})
        self.assertEqual(
            orders.mapped("scheduled_date_start"),
            [end - timedelta(hours=2), end - timedelta(hours=3)],
        )
        orders.write({"scheduled_duration": 1.0})
        self.assertEqual(
            orders.mapped("scheduled_date_end"),
            [end - timedelta(hours=1), end - timedelta(hours=2)],
        )

    def test_write_start_keeps_the_duration(self):
        """A start written alone ends the order its duration later; the end
        used to be set to the start itself."""
        order = self.Order.create(
            {"location_id": self.test_location.id, "scheduled_duration": 2.5}
        )
        start = fields.Datetime.to_datetime("2030-03-04 08:00:00")
        order.write({"scheduled_date_start": start})
        self.assertEqual(order.scheduled_date_end, start + timedelta(hours=2.5))
        self.assertEqual(order.scheduled_duration, 2.5)
