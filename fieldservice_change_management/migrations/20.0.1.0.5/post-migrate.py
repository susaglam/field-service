"""20.0.1.0.5: the generated help texts of this module were rewritten.

In May 2026 a script gave fields help texts that only repeated their name
("Parent Id. Linked record reference.", "Description."). They now explain the
field. A plain ``-u`` writes the new English help but keeps the old Dutch and
Turkish ones in ``ir_model_fields``, because the .po loader does not overwrite
a translation that exists. This clears them, also on the fields that inherit
the help (related fields, delegated and mixin copies); the module's .po files,
loaded right after this script, fill in the new ones. Where this module no
longer sets a help, the field shows the help of the module that defines it,
and that module's translation is reloaded. A view whose text was reworded has
its terms reloaded from this module's .po.
"""

import logging

from odoo import api
from odoo.tools.translate import TranslationImporter, get_po_paths

_logger = logging.getLogger(__name__)

# (model, field) whose help changed, its own or inherited
REWRITTEN = [
    ("change.log", "description"),
    ("change.log", "impact_id"),
    ("change.log", "implemented_on"),
    ("change.log", "location_id"),
    ("change.log", "tag_ids"),
    ("change.log", "type_id"),
    ("change.log", "user_id"),
    ("change.log.impact", "description"),
    ("change.log.impact", "log_impact_sequence"),
    ("change.log.stage", "description"),
    ("change.log.stage", "fold"),
    ("change.log.stage", "is_close"),
    ("change.log.stage", "stage_sequence"),
    ("change.log.tag", "description"),
    ("change.log.type", "description"),
    ("change.log.type", "log_type_sequence"),
    ("fsm.location", "change_log_ids"),
]

# (model, field, module): the help now comes from that module again
DROPPED = []

# views whose terms are reloaded from this module's .po
VIEWS = []

MODULE = "fieldservice_change_management"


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
    reload = [
        (module, f"{module}.field_{model.replace('.', '_')}__{name}")
        for model, name, module in DROPPED
    ] + [(MODULE, xmlid) for xmlid in VIEWS]
    if reload:
        importer = TranslationImporter(cr, verbose=False)
        for module, xmlid in reload:
            for lang in languages:
                for path in get_po_paths(module, lang):
                    importer.load_file(path, lang, xmlids=[xmlid])
        importer.save(overwrite=True, force_overwrite=True)
    _logger.info(
        "%s: old help translations cleared on %s field(s) for %s, %s reloaded",
        MODULE,
        cleared,
        ", ".join(languages),
        len(reload),
    )
