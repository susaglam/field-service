# Copyright (C) 2019 Brian McMaster, Open Source Integrators
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class FSMRecurringTemplate(models.Model):
    _name = "fsm.recurring.template"
    _description = "Recurring Field Service Order Template"
    _inherit = "mail.thread"

    name = fields.Char(required=True)
    active = fields.Boolean(default=True)
    description = fields.Text(
        help="Default description for recurring orders made from this template. It is "
        "copied into the recurring order when the template is chosen, and from there "
        "into each order it generates."
    )
    fsm_frequency_set_id = fields.Many2one(
        "fsm.frequency.set",
        "Frequency Set",
        help="Default schedule for recurring orders made from this template, e.g. "
        "every 12 months. Copied into the recurring order when the template is "
        "chosen; it can still be changed there.",
    )
    max_orders = fields.Integer(
        string="Maximum Orders", help="Maximium number of orders that will be created"
    )
    fsm_order_template_id = fields.Many2one(
        "fsm.template",
        string="Order Template",
        help="This is the order template that will be recurring",
    )
    company_id = fields.Many2one(
        "res.company",
        "Company",
        help="Company that can use this template; leave empty to share it with all "
        "companies. When the template is chosen, its company is copied to the "
        "recurring order, where an empty company must then be filled in.",
    )
