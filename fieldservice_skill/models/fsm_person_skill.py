# Copyright (C) 2018, Open Source Integrators
# Copyright (C) 2020, Brian McMaster
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import api, fields, models
from odoo.exceptions import ValidationError


class FSMPersonSkill(models.Model):
    _name = "fsm.person.skill"
    _rec_name = "skill_id"
    _description = "Field Service Worker Skill"

    person_id = fields.Many2one(
        "fsm.person",
        string="Field Service Worker",
        required=True,
        help="Field service worker who has this skill. A worker can have each skill "
        "only once; the Worker Skills report groups the skill lines by this worker.",
    )
    skill_id = fields.Many2one(
        "hr.skill",
        string="Skill",
        required=True,
        help="Skill the worker has, picked from the skills of the chosen skill type, "
        "e.g. Tiling under the type Bathroom installation. Orders requiring this "
        "skill can then be assigned to this worker, provided the other required "
        "skills match too.",
    )
    skill_level_id = fields.Many2one(
        "hr.skill.level",
        required=True,
        help="How well the worker masters this skill, chosen from the levels of the "
        "skill type, e.g. Beginner, Intermediate, Expert. Its percentage shows as the "
        "progress bar. Worker suggestions on orders check only the skill, not the "
        "level.",
    )
    skill_type_id = fields.Many2one(
        "hr.skill.type",
        required=True,
        help="Group the skill belongs to, e.g. Languages or Bathroom installation. It "
        "limits what you can pick here: both the skill and its level must belong to "
        "this type, otherwise the record cannot be saved.",
    )
    level_progress = fields.Integer(related="skill_level_id.level_progress", store=True)

    _person_skill_uniq = models.Constraint(
        "unique(person_id, skill_id)",
        "This person already has that skill!",
    )

    @api.constrains("skill_id", "skill_type_id")
    def _check_skill_type(self):
        for record in self:
            if record.skill_id not in record.skill_type_id.skill_ids:
                raise ValidationError(
                    self.env._(
                        "Skill %(skill)s is not one of the skills of skill type "
                        "%(skilltype)s. Pick a skill of that type, or add the skill "
                        "to the type under Employees > Configuration > Skill Types.",
                        skill=record.skill_id.name,
                        skilltype=record.skill_type_id.name,
                    )
                )

    @api.constrains("skill_type_id", "skill_level_id")
    def _check_skill_level(self):
        for record in self:
            if record.skill_level_id not in record.skill_type_id.skill_level_ids:
                raise ValidationError(
                    self.env._(
                        "Level %(skilllevel)s is not a level of skill type "
                        "%(skilltype)s. Pick one of that type's levels.",
                        skilllevel=record.skill_level_id.name,
                        skilltype=record.skill_type_id.name,
                    )
                )
