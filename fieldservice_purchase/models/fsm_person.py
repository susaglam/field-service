# Copyright (C) 2021 - TODAY, Open Source Integrators
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class FSMPerson(models.Model):
    _inherit = "fsm.person"

    pricelist_count = fields.Integer(
        compute="_compute_pricelist_count", string="# Pricelists"
    )

    # The vendor on product.supplierinfo is `partner_id` since Odoo 16; it was
    # `name` before. Searching the old name raised "Invalid field
    # product.supplierinfo.name" the moment a technician's form was opened,
    # because the count below is computed for the smart button on that form.
    def _compute_pricelist_count(self):
        for worker in self:
            # _origin: a new worker's contact (a form being filled in) has a NewId,
            # which a domain cannot use (20.0 logs a warning); it has none yet
            partner_id = worker.partner_id._origin.id
            worker.pricelist_count = partner_id and self.env[
                "product.supplierinfo"
            ].search_count([("partner_id", "=", partner_id)])

    def action_view_pricelists(self):
        for worker in self:
            pricelist = self.env["product.supplierinfo"].search(
                [("partner_id", "=", worker.partner_id.id)]
            )
            action = self.env["ir.actions.act_window"]._for_xml_id(
                "product.product_supplierinfo_type_action"
            )
            if len(pricelist) == 1:
                action["views"] = [
                    (self.env.ref("product.product_supplierinfo_form_view").id, "form")
                ]
                action["res_id"] = pricelist.ids[0]
            else:
                action["domain"] = [("id", "in", pricelist.ids)]
            return action
