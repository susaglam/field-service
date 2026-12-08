# Copyright (C) 2019 Brian McMaster
# Copyright (C) 2019 Open Source Integrators
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
from markupsafe import Markup

from odoo import api, fields, models
from odoo.exceptions import ValidationError


class SaleOrder(models.Model):
    _inherit = "sale.order"

    fsm_location_id = fields.Many2one(
        "fsm.location",
        string="Service Location",
        help="SO Lines generating a FSM order will be for this location",
        compute="_compute_fsm_location_id",
        precompute=True,
        store=True,
        readonly=False,
    )
    fsm_order_ids = fields.Many2many(
        "fsm.order",
        compute="_compute_fsm_order_ids",
        string="Field Service orders associated to this sale",
    )
    fsm_order_count = fields.Integer(
        string="FSM Orders", compute="_compute_fsm_order_ids"
    )

    @api.depends("order_line")
    def _compute_fsm_order_ids(self):
        for sale in self:
            fsm = self.env["fsm.order"].search(
                [
                    "|",
                    ("sale_id", "in", sale.ids),
                    ("sale_line_id", "in", sale.order_line.ids),
                ]
            )
            sale.fsm_order_ids = fsm
            sale.fsm_order_count = len(sale.fsm_order_ids)

    @api.depends("partner_id", "partner_shipping_id")
    def _compute_fsm_location_id(self):
        """
        Autofill the Sale Order's FS location with the partner_id,
        the partner_shipping_id or the partner_id.commercial_partner_id if
        they are FS locations.
        """
        for so in self:
            if so.partner_id.fsm_location:
                domain = [("partner_id", "=", so.partner_id.id)]
            else:
                domain = [
                    "|",
                    "|",
                    ("partner_id", "=", so.partner_id.id),
                    ("partner_id", "=", so.partner_shipping_id.id),
                    ("partner_id", "=", so.partner_id.commercial_partner_id.id),
                ]
            so.fsm_location_id = self.env["fsm.location"].search(domain, limit=1)

    def _prepare_line_fsm_values(self, line):
        """
        Prepare the values to create a new FSM Order from a sale order line.
        """
        self.ensure_one()
        templates = line.product_id.fsm_order_template_id
        vals = self._prepare_fsm_values(
            so_id=self.id, sol_id=line.id, templates=templates
        )
        return vals

    def _prepare_fsm_values(self, **kwargs):
        """
        Prepare the values to create a new FSM Order from a sale order.

        Pass the templates as a recordset in ``templates``. The older
        ``template_id`` / ``template_ids`` keywords are still read, so an
        override written against them keeps working.
        """
        self.ensure_one()
        templates = kwargs.get("templates")
        if templates is None:
            template_ids = kwargs.get("template_ids") or [kwargs.get("template_id")]
            templates = self.env["fsm.template"].browse(
                [tid for tid in template_ids if tid]
            )
        template_id = templates.id if len(templates) == 1 else False
        note = ""
        hours = 0.0
        categories = self.env["fsm.category"]
        for template in templates:
            note += template.instructions or ""
            hours += template.duration
            categories |= template.category_ids
        # The template's order type is otherwise only applied by the form
        # onchange, so orders created from a sale lost it.
        order_types = templates.type_id
        vals = {
            "location_id": self.fsm_location_id.id,
            "location_directions": self.fsm_location_id.direction,
            "request_early": self.expected_date,
            "scheduled_date_start": self.commitment_date or self.expected_date,
            "todo": note,
            "category_ids": [(6, 0, categories.ids)],
            "scheduled_duration": hours,
            "sale_id": kwargs.get("so_id", False),
            "sale_line_id": kwargs.get("sol_id", False),
            "template_id": template_id,
            "company_id": self.company_id.id,
        }
        # Only when the templates agree on one type; otherwise leave the key
        # out rather than blanking a type another module may default.
        if len(order_types) == 1:
            vals["type"] = order_types.id
        return vals

    def _field_service_generate_sale_fsm_orders(self, new_fsm_sol):
        """
        Generate the FSM Order for this sale order if it doesn't exist.
        """
        self.ensure_one()
        new_fsm_orders = self.env["fsm.order"]

        if new_fsm_sol:
            # An open one only: the sale's order that was cancelled with the
            # sale, or completed, is not planned anew (OCA 263b6f8e0).
            fsm_by_sale = self.env["fsm.order"].search(
                [
                    ("sale_id", "=", self.id),
                    ("sale_line_id", "=", False),
                    ("is_closed", "=", False),
                ]
            )
            if not fsm_by_sale:
                templates = new_fsm_sol.product_id.fsm_order_template_id
                vals = self._prepare_fsm_values(so_id=self.id, templates=templates)
                fsm_by_sale = self.env["fsm.order"].sudo().create(vals)
                new_fsm_orders |= fsm_by_sale
            new_fsm_sol.fsm_order_id = fsm_by_sale.id

        return new_fsm_orders

    def _field_service_generate_line_fsm_orders(self, new_fsm_sol):
        """
        Generate FSM Orders for the given sale order lines.

        Override this method to filter lines to generate FSM Orders for.
        """
        self.ensure_one()
        new_fsm_orders = self.env["fsm.order"]

        for line in new_fsm_sol:
            vals = self._prepare_line_fsm_values(line)
            fsm_by_line = self.env["fsm.order"].sudo().create(vals)
            line.fsm_order_id = fsm_by_line.id
            new_fsm_orders |= fsm_by_line

        return new_fsm_orders

    def _field_service_generate(self):
        """
        Generate FSM Orders for this sale order.

        Override this method to add new field_service_tracking types.
        """
        self.ensure_one()
        new_fsm_orders = self.env["fsm.order"]

        # Process lines set to FSM Sale
        new_fsm_sale_sol = self.order_line.filtered(
            lambda L: L.product_id.field_service_tracking == "sale"
            and L._needs_new_fsm_order()
        )
        new_fsm_orders |= self._field_service_generate_sale_fsm_orders(new_fsm_sale_sol)

        # Create new FSM Order for lines set to FSM Line
        new_fsm_line_sol = self.order_line.filtered(
            lambda L: L.product_id.field_service_tracking == "line"
            and L._needs_new_fsm_order()
        )

        new_fsm_orders |= self._field_service_generate_line_fsm_orders(new_fsm_line_sol)

        return new_fsm_orders

    def _field_service_generation(self):
        """
        Create Field Service Orders based on the products' configuration.
        :rtype: list(FSM Orders)
        :return: list of newly created FSM Orders
        """
        created_fsm_orders = self.env["fsm.order"]

        for sale in self:
            new_fsm_orders = self._field_service_generate()

            if len(new_fsm_orders) > 0:
                created_fsm_orders |= new_fsm_orders
                # If FSM Orders were created, post a message to the Sale Order
                sale._post_fsm_message(new_fsm_orders)

        return created_fsm_orders

    def _post_fsm_message(self, fsm_orders):
        """
        Post messages to the Sale Order and the newly created FSM Orders
        """
        self.ensure_one()
        # message_post_with_source logs a note in the order's chatter.
        # message_mail_with_source (used before) is Odoo's mass-mail helper: it
        # queued an e-mail without recipients per order, which failed in the
        # outgoing queue, instead of a note.
        for fsm_order in fsm_orders:
            fsm_order.message_post_with_source(
                "mail.message_origin_link",
                render_values={"self": fsm_order, "origin": self},
                subtype_xmlid="mail.mt_note",
            )
        # Markup links: a plain string body is escaped, so the sale order's
        # chatter showed the <a> tags as text instead of links to the orders.
        fsm_links = Markup("<br/>").join(
            fsm_order._get_html_link(title=fsm_order.name) for fsm_order in fsm_orders
        )
        self.message_post(
            body=self.env._("Field Service Order(s) Created: %s", fsm_links)
        )

    def _action_confirm(self):
        """On SO confirmation, some lines generate field service orders."""
        result = super()._action_confirm()
        # Every display type, not a list of them: saas-19.4 added
        # "line_subsection", which the old ("line_section", "line_note") list
        # let through as if it were a product line. A heading carries no
        # product, False != "no" held, and confirming any quotation with a
        # sub-heading raised "FSM Location must be set" for a sale with no
        # field service in it at all.
        if any(
            sol.product_id.field_service_tracking != "no"
            for sol in self.order_line.filtered(lambda x: not x.display_type)
        ):
            if not self.fsm_location_id:
                raise ValidationError(
                    self.env._(
                        "%(order)s has products that create field service orders, "
                        "but no Service Location. Set the Service Location (under "
                        "the delivery address) and confirm again.",
                        order=self.name,
                    )
                )
            self._field_service_generation_as_system()
        return result

    def _field_service_generation_as_system(self):
        """Generate the field service orders of a sale the user may change.

        Elevated: generating reads the service location and the order
        templates and searches the existing orders, all field-service records a
        seller has no rights on since only field-service users read them. Run
        as the seller, confirming a quotation with a field-service product
        raised AccessError. The seller's right on the sale itself is checked
        first; what follows is the system tying its own records together.
        """
        self.check_access("write")
        return self.sudo()._field_service_generation()

    def _action_cancel(self, *args, **kwargs):
        """A cancelled sale cancels its field service orders that are still open
        (OCA 263b6f8e0), so nobody is sent for work that was called off.
        Completed and already cancelled orders keep their stage.

        Elevated like _field_service_generation_as_system(): a seller may cancel
        the sale without rights on field service orders.
        """
        res = super()._action_cancel(*args, **kwargs)
        for sale in self.sudo():
            open_orders = sale.fsm_order_ids.filtered(lambda order: not order.is_closed)
            open_orders.action_cancel()
            # The stage change alone does not say why: the dispatcher sees it.
            for fsm_order in open_orders:
                fsm_order.message_post(
                    body=self.env._(
                        "Cancelled with sale order %s.", sale._get_html_link()
                    ),
                    subtype_xmlid="mail.mt_note",
                )
        return res

    def action_view_fsm_order(self):
        fsm_orders = self.mapped("fsm_order_ids")
        action = self.env["ir.actions.act_window"]._for_xml_id(
            "fieldservice.action_fsm_dash_order"
        )
        if len(fsm_orders) > 1:
            action["domain"] = [("id", "in", fsm_orders.ids)]
        elif len(fsm_orders) == 1:
            action["views"] = [(self.env.ref("fieldservice.fsm_order_form").id, "form")]
            action["res_id"] = fsm_orders.id
        else:
            action = {"type": "ir.actions.act_window_close"}
        return action

    def write(self, values):
        res = super().write(values)
        if "commitment_date" in values:
            scheduled_date_start = values["commitment_date"]
            # Elevated like _field_service_generation_as_system(): super().write()
            # has checked the user's right on the sale; a seller cannot read the
            # field service orders whose date follows it.
            for order in self.sudo():
                for fsm_order in order.fsm_order_ids:
                    fsm_order.scheduled_date_start = (
                        scheduled_date_start or order.expected_date
                    )
        return res
