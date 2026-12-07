# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo.tests import new_test_user
from odoo.tests.common import TransactionCase


class TestPortalAccess(TransactionCase):
    def test_portal_user_cannot_read_stock_moves(self):
        """A portal user (a customer with portal access) must not reach the
        company's stock moves. The module granted portal users read and write
        on every stock move, although no portal page uses them."""
        portal = new_test_user(
            self.env, login="fsm_stock_portal", groups="base.group_portal"
        )
        moves = self.env["stock.move"].with_user(portal)
        self.assertFalse(moves.has_access("read"))
        self.assertFalse(moves.has_access("write"))

    def test_module_grants_nothing_to_portal_users(self):
        """Neither does it grant portal users products or units of measure (a
        shop module may, for published products; this one has no reason to)."""
        grants = self.env["ir.model.data"].search(
            [("module", "=", "fieldservice_stock"), ("model", "=", "ir.access")]
        )
        portal = self.env.ref("base.group_portal")
        self.assertFalse(
            self.env["ir.access"]
            .browse(grants.mapped("res_id"))
            .filtered(lambda access: access.group_id == portal)
        )
