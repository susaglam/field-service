# Copyright (C) 2018 - TODAY, Open Source Integrators
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class FSMLocationPerson(models.Model):
    _name = "fsm.location.person"
    _description = "Field Service Location Person Info"
    _rec_name = "location_id"
    _order = "sequence"

    location_id = fields.Many2one(
        "fsm.location",
        string="Location",
        required=True,
        index=True,
        help="The location this worker is preferred for. A worker can be linked to "
        "the same location only once; the link shows both on the location's Preferred "
        "Workers tab and on the worker's Linked Locations tab.",
    )
    person_id = fields.Many2one(
        "fsm.person",
        string="Worker",
        required=True,
        index=True,
        help="The worker preferred for this location, for example the fitter who "
        "already knows the house. Drag the lines to rank them. When you request "
        "workers on a work order at this location, the list opens filtered on these "
        "workers.",
    )
    sequence = fields.Integer(required=True, default="10")
    phone = fields.Char(related="person_id.phone")
    email = fields.Char(related="person_id.email")
    owner_id = fields.Many2one(related="location_id.owner_id", string="Owner")
    contact_id = fields.Many2one(related="location_id.contact_id", string="Contact")

    _location_person_uniq = models.Constraint(
        "unique(location_id,person_id)",
        "The worker is already linked to this location.",
    )
