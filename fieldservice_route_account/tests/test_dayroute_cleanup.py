# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from datetime import timedelta

from odoo import Command, fields
from odoo.tests.common import TransactionCase


class TestDayrouteCleanup(TransactionCase):
    """fieldservice_route deletes a day route its last order leaves; one that
    holds a cash count of collected money must stay."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.worker = cls.env["fsm.person"].create({"name": "Cash Worker"})
        cls.route = cls.env["fsm.route"].create(
            {
                "name": "Cash Route",
                "fsm_person_id": cls.worker.id,
                "day_ids": [Command.set(cls.env["fsm.route.day"].search([]).ids)],
            }
        )
        cls.location = cls.env.ref("fieldservice.test_location")
        cls.location.fsm_route_id = cls.route
        cls.journal = cls.env["account.journal"].search(
            [("company_id", "=", cls.env.company.id), ("type", "in", ("bank", "cash"))],
            limit=1,
        )

    def _order(self):
        return self.env["fsm.order"].create(
            {
                "location_id": self.location.id,
                "person_id": self.worker.id,
                "scheduled_date_start": fields.Datetime.now(),
            }
        )

    def test_empty_day_route_without_cash_is_deleted(self):
        order = self._order()
        dayroute = order.dayroute_id
        order.write({"scheduled_date_start": fields.Datetime.now() + timedelta(days=1)})
        self.assertFalse(dayroute.exists())

    def test_day_route_with_a_cash_count_stays(self):
        order = self._order()
        dayroute = order.dayroute_id
        self.env["fsm.route.dayroute.payment"].create(
            {"dayroute_id": dayroute.id, "journal_id": self.journal.id}
        )
        order.write({"scheduled_date_start": fields.Datetime.now() + timedelta(days=1)})
        self.assertTrue(dayroute.exists())
        self.assertTrue(dayroute.dayroute_payment_ids)
