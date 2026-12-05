"""20.0.1.0.2: the generated help texts of this module were rewritten.

In May 2026 a script gave fields help texts that only repeated their name
("Parent Id. Linked record reference.", "Description."). They now explain the
field. A plain ``-u`` writes the new English help but keeps the old Dutch and
Turkish ones in ``ir_model_fields``, because the .po loader does not overwrite
a translation that exists. This clears them; the module's .po files, loaded
right after this script, fill in the new ones.

A help this module no longer sets falls back to the field's own
definition; its translations are reloaded from the module that
defines it.
"""

import logging

from odoo import api
from odoo.tools.translate import TranslationImporter, get_po_paths

_logger = logging.getLogger(__name__)

# (model, field) whose help this module now words differently
REWRITTEN = [
    ("fsm.location", "fsm_route_id"),
    ("fsm.order", "dayroute_id"),
    ("fsm.route", "day_ids"),
    ("fsm.route", "fsm_person_id"),
    ("fsm.route.dayroute", "date"),
    ("fsm.route.dayroute", "end_location_id"),
    ("fsm.route.dayroute", "last_location_id"),
    ("fsm.route.dayroute", "latitude"),
    ("fsm.route.dayroute", "longitude"),
    ("fsm.route.dayroute", "max_allow_time"),
    ("fsm.route.dayroute", "order_ids"),
    ("fsm.route.dayroute", "route_id"),
    ("fsm.route.dayroute", "stage_id"),
    ("fsm.route.dayroute", "start_location_id"),
    ("fsm.route.dayroute", "team_id"),
    ("fsm.route.dayroute", "work_time"),
]

# (model, field, module): this module no longer sets the help, so the field
# shows that module's help again, with that module's translations
DROPPED = [
    ("fsm.stage", "stage_type", "fieldservice"),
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
    pairs = REWRITTEN + [(model, name) for model, name, _module in DROPPED]
    for model, name in pairs:
        field = fields_model._get(model, name)
        if field:
            field.update_field_translations("help", dict.fromkeys(languages, False))
            cleared += 1
    importer = TranslationImporter(cr, verbose=False)
    for model, name, module in DROPPED:
        table = model.replace(".", "_")
        xmlid = f"{module}.field_{table}__{name}"
        for lang in languages:
            for path in get_po_paths(module, lang):
                importer.load_file(path, lang, xmlids=[xmlid])
    importer.save(overwrite=True, force_overwrite=True)
    _logger.info(
        "%s: old help translations cleared on %s field(s) for %s",
        __name__,
        cleared,
        ", ".join(languages),
    )
