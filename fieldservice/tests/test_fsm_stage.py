# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo.exceptions import ValidationError
from odoo.tests.common import TransactionCase


class TestFSMStageColor(TransactionCase):
    def setUp(self):
        super().setUp()
        self.stage = self.env["fsm.stage"].create(
            {"name": "Colour test", "stage_type": "order", "sequence": 99}
        )

    def test_custom_color_can_be_cleared(self):
        """Clearing the colour is allowed: the check ran len(False) on an
        emptied colour and raised TypeError."""
        self.stage.custom_color = "#FF8800"
        self.stage.custom_color = False
        self.assertFalse(self.stage.custom_color)

    def test_custom_color_must_be_a_hex_code(self):
        with self.assertRaisesRegex(ValidationError, "is not a colour code"):
            self.stage.custom_color = "orange"

    def test_colours_of_several_stages_at_once(self):
        """The check reads each stage, not self as one record."""
        other = self.env["fsm.stage"].create(
            {"name": "Colour test 2", "stage_type": "order", "sequence": 98}
        )
        (self.stage | other).write({"custom_color": "#00AA00"})
        self.assertEqual(other.custom_color, "#00AA00")
