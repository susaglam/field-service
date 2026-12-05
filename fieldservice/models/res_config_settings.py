# Copyright (C) 2018 - TODAY, Open Source Integrators
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import api, fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    # Groups
    group_fsm_team = fields.Boolean(
        string="Manage Teams",
        implied_group="fieldservice.group_fsm_team",
        help="Shows teams: the Team field on orders, order templates and stages, the "
        "Teams dashboard and the Configuration > Workers > Teams menu. Use it to "
        "split work between groups of workers, for example an installation team and a "
        "service team, each with its own stages.",
    )
    group_fsm_category = fields.Boolean(
        string="Manage Categories",
        implied_group="fieldservice.group_fsm_category",
        help="Shows worker categories, for example Plumber or Electrician: on "
        "workers, on order templates and on orders under Requirements, plus the "
        "Configuration > Workers > Categories menu. Use them to record which kind of "
        "worker an order needs.",
    )
    group_fsm_tag = fields.Boolean(
        string="Manage Tags",
        implied_group="fieldservice.group_fsm_tag",
        help="Shows the Tags field on orders (form and kanban cards) and the "
        "Configuration > Orders > Tags menu, so you can label orders freely, for "
        "example 'Key at neighbours' or 'Second visit'.",
    )
    group_fsm_equipment = fields.Boolean(
        string="Manage Equipment",
        implied_group="fieldservice.group_fsm_equipment",
        help="Shows equipment: the Equipments menus under Dashboard, Master Data and "
        "Reporting, an Equipments tab on orders and an Equipment button on locations. "
        "Use it to record what is installed at a customer's site, such as a boiler or "
        "a shower pump, and link it to orders. Needed for equipment auto-fill, "
        "maintenance and repair.",
    )
    group_fsm_template = fields.Boolean(
        string="Manage Template",
        implied_group="fieldservice.group_fsm_template",
        help="Shows the Template field on orders and the Master Data > Templates "
        "menu. Picking a template on an order fills in its instructions, worker "
        "categories, duration, order type and team, for example a standard one-hour "
        "measuring visit.",
    )
    group_fsm_territory = fields.Boolean(
        string="Manage Territory",
        implied_group="fieldservice.group_fsm_territory",
        help="Shows territories: the Territory tab on locations (territory, branch, "
        "district, region and their managers), the Territories tab on workers, and "
        "grouping orders and equipment by territory, branch, district or region. The "
        "territories themselves are kept under Settings > Users & Companies.",
    )

    # Modules
    module_fieldservice_account = fields.Boolean(
        string="Invoice your FSM orders",
        help="Ticking this installs the Field Service - Accounting module (and "
        "Invoicing if needed). It links orders to customer invoices: an Invoices "
        "button on the order, the related orders on the invoice and an Is Invoiceable "
        "flag on stages. Sell FSM orders builds on it.",
    )
    module_fieldservice_activity = fields.Boolean(
        string="Manage FSM Activities",
        help="Ticking this installs the Field Service Activity module: a checklist of "
        "activities on each order, filled from the order template and extendable by "
        "hand. Activities marked required must be done before the order can be "
        "completed, for example 'Test for leaks'.",
    )
    module_fieldservice_agreement = fields.Boolean(
        string="Manage Agreements",
        help="Ticking this installs the Field Service - Agreements module: link "
        "orders and equipment to an agreement (contract), see a worker's agreements, "
        "and open an agreement's service orders from a button on it. Needs the "
        "fieldservice_agreement and OCA agreement modules on the server; without them "
        "ticking has no effect.",
    )
    module_fieldservice_change_management = fields.Boolean(
        string="Change Management",
        help="Ticking this installs the Location Change Journal module: a log per "
        "location of what changed at the site, with stage, impact and type, for "
        "example 'bath replaced by a walk-in shower'. The next technician sees the "
        "current state of the site. It is not IT change management.",
    )
    module_fieldservice_crm = fields.Boolean(
        string="CRM",
        help="Ticking this installs the Field Service - CRM module (and the CRM app "
        "if needed): create orders straight from an opportunity with its FS Orders "
        "button, useful for a measuring or survey visit before you send the quote.",
    )
    module_fieldservice_distribution = fields.Boolean(
        string="Manage Distribution",
        help="Ticking this installs the Field Service - Distribution module: mark a "
        "location as a distribution point and give other locations a Distribution "
        "Parent, to model a supply network such as water, electricity, gas or "
        "telecom. The distribution point lists the locations it feeds.",
    )
    module_fieldservice_fleet = fields.Boolean(
        string="Link FSM vehicles to Fleet vehicles",
        help="Ticking this installs the Field Service Fleet module, together with "
        "Manage Vehicles and the Fleet app if needed: Field Service vehicles are "
        "linked to Fleet vehicles and workers to Fleet drivers. Fleet may hold more "
        "vehicles than the ones used for field work.",
    )
    module_fieldservice_location_builder = fields.Boolean(
        string="Use FSM Location Builder",
        help="Ticking this installs the Field Service Location Builder module: a "
        "wizard on a location that creates a whole tree of sub-locations in one go, "
        "for example 3 buildings with 4 floors of 6 apartments each, instead of "
        "entering them one by one.",
    )
    module_fieldservice_maintenance = fields.Boolean(
        string="Link FSM orders to maintenance requests",
        help="Ticking this installs the Field Service - Maintenance module (and the "
        "Maintenance app if needed): Field Service equipment and maintenance "
        "equipment are merged, a maintenance request for such equipment creates an "
        "order, and an order of type Maintenance creates a maintenance request. Shown "
        "only when Manage Equipment is on.",
    )
    module_fieldservice_project = fields.Boolean(
        string="Projects and Tasks",
        help="Ticking this installs the Field Service - Project module (and the "
        "Project app if needed): create orders from a project or a project task, for "
        "example the installation visit of a bathroom renovation project, and see "
        "them on the project.",
    )
    module_fieldservice_purchase = fields.Boolean(
        string="Manage subcontractors and their pricelists",
        help="Ticking this installs the Field Service - Purchase module (and Purchase "
        "if needed) for subcontractors: set a worker as the vendor on vendor "
        "pricelists to record their rates, and open those from the Pricelists button "
        "on the worker.",
    )
    module_fieldservice_recurring = fields.Boolean(
        string="Manage Recurring Orders",
        help="Ticking this installs the Field Service Recurring Work Orders module: "
        "recurring orders based on frequency rules create orders automatically on "
        "schedule, for example a yearly boiler service at the same location.",
    )
    module_fieldservice_repair = fields.Boolean(
        string="Link FSM orders to MRP Repair orders",
        help="Ticking this installs the Field Service - Repair module (with Repairs "
        "and equipment stock if needed) and turns on Manage Equipment: saving an "
        "order of type Repair for a piece of equipment creates a linked repair order, "
        "where parts can be added, replaced or removed.",
    )
    module_fieldservice_route = fields.Boolean(
        string="Manage routes",
        help="Ticking this installs the Field Service Route module: once an order is "
        "assigned to a worker and scheduled, it is put on that worker's day route "
        "automatically. A day route is the ordered list of stops for one worker or "
        "vehicle on one day.",
    )
    module_fieldservice_sale = fields.Boolean(
        string="Sell FSM orders",
        help="Ticking this installs the Field Service - Sales module, with Sales and "
        "Invoice your FSM orders: a product can be set to create one order per sales "
        "order or per sales line when the quotation is confirmed, for example an "
        "installation service that becomes a work order.",
    )
    module_fieldservice_size = fields.Boolean(
        string="Manage sizes for orders and locations",
        help="Ticking this installs the Field Service Sizes module: record sizes on "
        "locations, for example 12 m2 of tiling or 8 radiators, and an order takes "
        "the size that matches its order type, useful for estimating time and "
        "materials.",
    )
    module_fieldservice_skill = fields.Boolean(
        string="Manage Skills",
        help="Ticking this installs the Field Service - Skills module (with employee "
        "skills): give workers skills with a level, attach skills to categories, and "
        "the order's worker list is narrowed to those with the required skills, so a "
        "tiler is not sent to an electrical job.",
    )
    module_fieldservice_stock = fields.Boolean(
        string="Use Odoo Logistics",
        help="Ticking this installs the Field Service - Stock module (and Inventory "
        "if needed): orders get a warehouse and stock moves, so materials go to or "
        "come back from the service location through transfers linked to the order, "
        "for example two mixer taps for an installation.",
    )
    module_fieldservice_vehicle = fields.Boolean(
        string="Manage Vehicles",
        help="Ticking this installs the Field Service Vehicles module: keep a list of "
        "service vans, give each worker a vehicle, and an order takes the vehicle of "
        "the worker it is assigned to. Link FSM vehicles to Fleet vehicles builds on "
        "it.",
    )
    module_fieldservice_substatus = fields.Boolean(
        string="Manage Sub-Statuses",
        help="Ticking this installs the Field Service - Sub-Status module: finer "
        "statuses within a stage, for example Waiting for parts or Signature missing. "
        "Each stage sets the sub-status an order gets on entering it and the "
        "sub-statuses allowed while it is there.",
    )
    module_fieldservice_timeline = fields.Boolean(
        string="Allow Field Service Web Timeline View",
        help="Ticking this installs the Field Service Web Timeline module: a timeline "
        "view of orders with one row per worker, each order drawn from scheduled "
        "start to end, like a planning board. Needs the fieldservice_timeline and OCA "
        "web_timeline modules on the server; without them ticking has no effect.",
    )

    # Companies
    auto_populate_persons_on_location = fields.Boolean(
        string="Auto-populate Workers on Location based on Territory",
        related="company_id.auto_populate_persons_on_location",
        readonly=False,
    )
    auto_populate_equipments_on_order = fields.Boolean(
        string="Auto-populate equipments on Order based on the Location",
        related="company_id.auto_populate_equipments_on_order",
        readonly=False,
    )
    search_on_complete_name = fields.Boolean(
        string="Search Location By Hierarchy",
        related="company_id.search_on_complete_name",
        readonly=False,
    )
    fsm_order_request_late_lowest = fields.Float(
        string="Hours of Buffer for Lowest Priority FS Orders",
        related="company_id.fsm_order_request_late_lowest",
        readonly=False,
    )
    fsm_order_request_late_low = fields.Float(
        string="Hours of Buffer for Low Priority FS Orders",
        related="company_id.fsm_order_request_late_low",
        readonly=False,
    )
    fsm_order_request_late_medium = fields.Float(
        string="Hours of Buffer for Medium Priority FS Orders",
        related="company_id.fsm_order_request_late_medium",
        readonly=False,
    )
    fsm_order_request_late_high = fields.Float(
        string="Hours of Buffer for High Priority FS Orders",
        related="company_id.fsm_order_request_late_high",
        readonly=False,
    )

    # Dependencies
    @api.onchange("group_fsm_equipment")
    def _onchange_group_fsm_equipment(self):
        if not self.group_fsm_equipment:
            self.auto_populate_equipments_on_order = False

    @api.onchange("module_fieldservice_repair")
    def _onchange_module_fieldservice_repair(self):
        if self.module_fieldservice_repair:
            self.group_fsm_equipment = True
