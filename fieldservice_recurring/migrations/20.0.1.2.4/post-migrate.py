"""20.0.1.2.4: the generated help texts of this module were rewritten.

In May 2026 a script gave fields help texts that only repeated their name
("Parent Id. Linked record reference.", "Description."). They now explain the
field. A plain ``-u`` writes the new English help but keeps the old Dutch and
Turkish ones in ``ir_model_fields``, because the .po loader does not overwrite
a translation that exists. This clears them; the module's .po files, loaded
right after this script, fill in the new ones.
"""

import logging

from odoo import api

_logger = logging.getLogger(__name__)

# (model, field) whose help this module now words differently
REWRITTEN = [
    ("fsm.frequency", "apr"),
    ("fsm.frequency", "aug"),
    ("fsm.frequency", "company_id"),
    ("fsm.frequency", "dec"),
    ("fsm.frequency", "feb"),
    ("fsm.frequency", "fr"),
    ("fsm.frequency", "interval_type"),
    ("fsm.frequency", "jan"),
    ("fsm.frequency", "jul"),
    ("fsm.frequency", "jun"),
    ("fsm.frequency", "mar"),
    ("fsm.frequency", "may"),
    ("fsm.frequency", "mo"),
    ("fsm.frequency", "month_day"),
    ("fsm.frequency", "nov"),
    ("fsm.frequency", "oct"),
    ("fsm.frequency", "sa"),
    ("fsm.frequency", "sep"),
    ("fsm.frequency", "su"),
    ("fsm.frequency", "th"),
    ("fsm.frequency", "tu"),
    ("fsm.frequency", "use_bymonth"),
    ("fsm.frequency", "use_setpos"),
    ("fsm.frequency", "we"),
    ("fsm.frequency.set", "fsm_frequency_ids"),
    ("fsm.order", "fsm_recurring_id"),
    ("fsm.recurring", "company_id"),
    ("fsm.recurring", "description"),
    ("fsm.recurring", "equipment_ids"),
    ("fsm.recurring", "fsm_frequency_set_id"),
    ("fsm.recurring", "fsm_order_ids"),
    ("fsm.recurring", "fsm_recurring_template_id"),
    ("fsm.recurring", "location_id"),
    ("fsm.recurring", "person_id"),
    ("fsm.recurring", "start_date"),
    ("fsm.recurring", "team_id"),
    ("fsm.recurring.template", "company_id"),
    ("fsm.recurring.template", "description"),
    ("fsm.recurring.template", "fsm_frequency_set_id"),
]


def migrate(cr, version):
    env = api.Environment(cr, api.SUPERUSER_ID, {})
    languages = [
        code for code, _name in env["res.lang"].get_installed() if code != "en_US"
    ]
    if not languages:
        return
    fields_model = env["ir.model.fields"]
    cleared = 0
    pairs = REWRITTEN
    for model, name in pairs:
        field = fields_model._get(model, name)
        if field:
            field.update_field_translations("help", dict.fromkeys(languages, False))
            cleared += 1
    _logger.info(
        "%s: old help translations cleared on %s field(s) for %s",
        __name__,
        cleared,
        ", ".join(languages),
    )
