# Copyright (C) 2019, Patrick Wilson
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class FSMOrder(models.Model):
    _inherit = "fsm.order"

    opportunity_id = fields.Many2one(
        "crm.lead",
        tracking=True,
        help="The CRM opportunity this work order belongs to, e.g. the measuring "
        "visit for a renovation quote. Linked orders are counted on the opportunity's "
        "FS Orders button; changes to this field are tracked in the chatter.",
    )
