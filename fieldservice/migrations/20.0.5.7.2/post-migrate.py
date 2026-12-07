"""20.0.5.7.2: the generated help texts of this module were rewritten.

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
    ("fsm.category", "description"),
    ("fsm.category", "parent_id"),
    ("fsm.equipment", "hide"),
    ("fsm.equipment", "managed_by_id"),
    ("fsm.equipment", "owned_by_id"),
    ("fsm.equipment", "stage_id"),
    ("fsm.location", "contact_id"),
    ("fsm.location", "description"),
    ("fsm.location", "direction"),
    ("fsm.location", "fsm_location"),
    ("fsm.location", "fsm_location_ids"),
    ("fsm.location", "fsm_person"),
    ("fsm.location", "hide"),
    ("fsm.location", "owned_location_ids"),
    ("fsm.location", "parent_id"),
    ("fsm.location", "parent_path"),
    ("fsm.location", "service_location_id"),
    ("fsm.location", "stage_id"),
    ("fsm.location", "territory_manager_id"),
    ("fsm.location", "type"),
    ("fsm.location.person", "contact_id"),
    ("fsm.location.person", "location_id"),
    ("fsm.location.person", "person_id"),
    ("fsm.model.mixin", "hide"),
    ("fsm.model.mixin", "stage_id"),
    ("fsm.order", "current_date"),
    ("fsm.order", "internal_type"),
    ("fsm.order", "person_ids"),
    ("fsm.order", "signature"),
    ("fsm.order", "signed_by"),
    ("fsm.order", "signed_on"),
    ("fsm.order.type", "internal_type"),
    ("fsm.person", "fsm_location"),
    ("fsm.person", "fsm_location_ids"),
    ("fsm.person", "fsm_person"),
    ("fsm.person", "hide"),
    ("fsm.person", "location_ids"),
    ("fsm.person", "owned_location_ids"),
    ("fsm.person", "service_location_id"),
    ("fsm.person", "stage_id"),
    ("fsm.person", "territory_ids"),
    ("fsm.person", "type"),
    ("fsm.person.calendar.filter", "person_checked"),
    ("fsm.person.calendar.filter", "person_id"),
    ("fsm.person.calendar.filter", "user_id"),
    ("fsm.stage", "company_id"),
    ("fsm.stage", "description"),
    ("fsm.stage", "team_ids"),
    ("fsm.tag", "parent_id"),
    ("fsm.team", "description"),
    ("fsm.team", "order_ids"),
    ("fsm.team", "stage_ids"),
    ("fsm.template", "category_ids"),
    ("fsm.template", "instructions"),
    ("fsm.template", "type_id"),
    ("res.company", "auto_populate_equipments_on_order"),
    ("res.company", "auto_populate_persons_on_location"),
    ("res.company", "fsm_order_request_late_high"),
    ("res.company", "fsm_order_request_late_low"),
    ("res.company", "fsm_order_request_late_lowest"),
    ("res.company", "fsm_order_request_late_medium"),
    ("res.config.settings", "auto_populate_equipments_on_order"),
    ("res.config.settings", "auto_populate_persons_on_location"),
    ("res.config.settings", "fsm_order_request_late_high"),
    ("res.config.settings", "fsm_order_request_late_low"),
    ("res.config.settings", "fsm_order_request_late_lowest"),
    ("res.config.settings", "fsm_order_request_late_medium"),
    ("res.config.settings", "group_fsm_category"),
    ("res.config.settings", "group_fsm_equipment"),
    ("res.config.settings", "group_fsm_tag"),
    ("res.config.settings", "group_fsm_team"),
    ("res.config.settings", "group_fsm_template"),
    ("res.config.settings", "group_fsm_territory"),
    ("res.config.settings", "module_fieldservice_account"),
    ("res.config.settings", "module_fieldservice_activity"),
    ("res.config.settings", "module_fieldservice_agreement"),
    ("res.config.settings", "module_fieldservice_change_management"),
    ("res.config.settings", "module_fieldservice_crm"),
    ("res.config.settings", "module_fieldservice_distribution"),
    ("res.config.settings", "module_fieldservice_fleet"),
    ("res.config.settings", "module_fieldservice_location_builder"),
    ("res.config.settings", "module_fieldservice_maintenance"),
    ("res.config.settings", "module_fieldservice_project"),
    ("res.config.settings", "module_fieldservice_purchase"),
    ("res.config.settings", "module_fieldservice_recurring"),
    ("res.config.settings", "module_fieldservice_repair"),
    ("res.config.settings", "module_fieldservice_route"),
    ("res.config.settings", "module_fieldservice_sale"),
    ("res.config.settings", "module_fieldservice_size"),
    ("res.config.settings", "module_fieldservice_skill"),
    ("res.config.settings", "module_fieldservice_stock"),
    ("res.config.settings", "module_fieldservice_substatus"),
    ("res.config.settings", "module_fieldservice_timeline"),
    ("res.config.settings", "module_fieldservice_vehicle"),
    ("res.partner", "fsm_location"),
    ("res.partner", "fsm_location_ids"),
    ("res.partner", "fsm_person"),
    ("res.partner", "owned_location_ids"),
    ("res.partner", "service_location_id"),
    ("res.partner", "type"),
    ("res.territory", "person_id"),
    ("res.territory", "person_ids"),
]

# (model, field, module): the help now comes from that module again
DROPPED = []

# views whose terms are reloaded from this module's .po
VIEWS = [
    "fieldservice.res_config_settings_view_form",
]

MODULE = "fieldservice"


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
