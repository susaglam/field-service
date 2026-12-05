"""20.0.1.0.4: the generated help texts of this module were rewritten.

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
    ("fsm.category", "skill_ids"),
    ("fsm.order", "skill_ids"),
    ("fsm.person", "skill_ids"),
    ("fsm.person.skill", "person_id"),
    ("fsm.person.skill", "skill_id"),
    ("fsm.person.skill", "skill_level_id"),
    ("fsm.person.skill", "skill_type_id"),
    ("fsm.template", "skill_ids"),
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
