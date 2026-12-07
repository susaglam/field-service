# Copyright (C) 2019 Open Source Integrators
# Copyright (C) 2019 Serpent consulting Services
# Copyright 2022 Tecnativa - Víctor Martínez
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).

from datetime import datetime

from odoo.tests import Form, common


class FSMOrderRouteCase(common.TransactionCase):
    def setUp(self):
        super().setUp()
        self.fsm_stage_obj = self.env["fsm.stage"]
        self.fsm_order_obj = self.env["fsm.order"]
        self.fsm_route_obj = self.env["fsm.route"]
        self.test_person = self.env.ref("fieldservice.test_person")
        self.test_location = self.env.ref("fieldservice.test_location")
        date = datetime.now()
        self.date = date.replace(microsecond=0)
        self.days = [
            self.env.ref("fieldservice_route.fsm_route_day_0").id,
            self.env.ref("fieldservice_route.fsm_route_day_1").id,
            self.env.ref("fieldservice_route.fsm_route_day_2").id,
            self.env.ref("fieldservice_route.fsm_route_day_3").id,
            self.env.ref("fieldservice_route.fsm_route_day_4").id,
            self.env.ref("fieldservice_route.fsm_route_day_5").id,
            self.env.ref("fieldservice_route.fsm_route_day_6").id,
        ]
        self.fsm_route_id = self.fsm_route_obj.create(
            {
                "name": "Demo Route",
                "max_order": 10,
                "fsm_person_id": self.test_person.id,
                "day_ids": [(6, 0, self.days)],
            }
        )
        self.test_location.fsm_route_id = self.fsm_route_id.id

    def test_create_day_route(self):
        order_form = Form(self.fsm_order_obj)
        order_form.location_id = self.test_location
        order_form.scheduled_date_start = self.date
        order = order_form.save()
        self.assertEqual(order.person_id, self.test_person)
        self.assertEqual(order.fsm_route_id, self.test_location.fsm_route_id)
        self.assertEqual(order.dayroute_id.person_id, order.person_id)
        self.assertEqual(order.dayroute_id.date, order.scheduled_date_start.date())
        self.assertEqual(order.dayroute_id.route_id, order.fsm_route_id)

    def test_route_without_worker_keeps_the_assigned_worker(self):
        """A location moved to a route without a worker leaves the worker of
        its open orders alone. The worker used to be cleared."""
        order = self.fsm_order_obj.create(
            {"location_id": self.test_location.id, "scheduled_date_start": self.date}
        )
        self.assertEqual(order.person_id, self.test_person)
        no_worker = self.fsm_route_obj.create(
            {
                "name": "Route without a worker",
                "max_order": 10,
                "day_ids": [(6, 0, self.days)],
            }
        )
        self.test_location.fsm_route_id = no_worker
        self.assertEqual(order.fsm_route_id, no_worker)
        self.assertEqual(order.person_id, self.test_person)

    def test_closed_order_keeps_its_worker_when_the_route_changes(self):
        """Moving a location to another route gives its open orders the new
        route's worker and leaves who did a finished order as it was."""
        finished = self.fsm_order_obj.create(
            {"location_id": self.test_location.id, "scheduled_date_start": self.date}
        )
        still_open = self.fsm_order_obj.create(
            {"location_id": self.test_location.id, "scheduled_date_start": self.date}
        )
        finished.action_complete()
        self.assertTrue(finished.is_closed)
        second_fitter = self.env["fsm.person"].create({"name": "Second fitter"})
        second_route = self.fsm_route_obj.create(
            {
                "name": "Second route",
                "max_order": 10,
                "fsm_person_id": second_fitter.id,
                "day_ids": [(6, 0, self.days)],
            }
        )
        self.test_location.fsm_route_id = second_route
        self.assertEqual(finished.person_id, self.test_person)
        self.assertEqual(still_open.person_id, second_fitter)
