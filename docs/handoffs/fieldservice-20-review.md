# Devam noktası — fieldservice-20-review

updated: 2026-12-08 · branch: 20.0 (+ fix/20.0-ux in worktree) · written: before auto-compact

**State (2026-12-08):** owner order "P1'i 20.0'a al ve push'la sonra sırayla devam et".
- P1 on 20.0 and pushed: af3e8c0c5 (fieldservice: multi-order schedule, start keeps duration,
  worker search by location), 3d408fce5 (fieldservice_sale: confirmation message links + note,
  copy=False), be287fda5 (fieldservice_timesheet report), 48fbb4ea7 (fieldservice_stock portal
  grants removed), bba6ec9dd (fieldservice_recurring + fieldservice_activity template overwrite).
- P1 deployed to erp.badkamertien.nl 2026-12-08 10:25 with safe_update_module.sh after a
  rehearsal on a copy (fieldservice 20.0.5.7.4, _sale 1.3.2, _stock 2.1.6, _timesheet 1.0.2,
  _recurring 1.2.5; 0 ERROR, 0 5xx, portal grants 0, ~35 s downtime).
- CI: ce24bcac2 (OCA 20.0 workflows), 24df31f65 (no warnings in test log), 45f58489c (CI
  installs demo data: with_demo = True in $ODOO_RC). GitHub run of 45f58489c: 215 tests, 4 failed
  (3 fieldservice_route_account, see below; 1 stage_server_action, fixed in dc5881237).
- 722aba124 fieldservice_route: OCA 1b002bfbd day-route fix, Maximum Orders 0 = no limit, route
  worker set at create, portal grants removed; route_account keeps day routes with cash counts.
- dc5881237 OCA fixes size / equipment_stock / stage_server_action; 35a35ffec README table,
  metapackage, copier 20.0, dead 18.0 migrations removed. Pushed (20.0 = 35a35ffec).

**In progress:** branch `fix/20.0-ux` in worktree `E:/cs-odoo-worktrees/fs-p1` (NOT committed):
13 empty-state helps, 3 action names (Impacts, Tags, Change Types), 16 rewritten error messages
(what/why/how), fsm.stage colour check fix (crashed on an emptied colour) and fsm.size order-size
check fix (singleton), new tests test_fsm_stage.py + size test, versions bumped in 10 modules.
Translations NOT done yet: .pot/.po untouched. Old-code proof worktree `E:/cs-odoo-worktrees/fs-ux-old`.

**Next single step:** read the combined test (all 34 modules, KEEP_DB) and the old-code proof;
export the .pot of the 10 changed modules from the kept database, add only the new msgids /
drop the replaced ones (full export carries terms of optional modules), fill nl_NL + tr_TR
(base_territory: nl_NL.po + tr.po); pre-commit under WSL on a copy; commit; rebase onto 20.0;
`git merge --ff-only` in the main checkout; push; drop the kept database; remove fs-ux-old.

**Open owner decisions:** deploy the live modules changed since 10:25 (fieldservice, _stock,
_project, _sale, _recurring, base_territory) - recommend one batch after fix/20.0-ux;
install fieldservice_purchase + fieldservice_substatus on erp (were on 19.4); port
fieldservice_timeline (needs OCA web_timeline 20.0 in the addons bundle); OCA features
(appointment confirmation link vs cs_appointment_fieldservice, report equipment/signature).

**Traps met this session:** Odoo 20 installs no demo data and OCA's 20.0 CI does not ask
(fixed in 45f58489c). A stored compute that skips closed records left a closed order without
worker when it was closed before the compute ran (fixed by setting the worker at create,
722aba124). polib writes CRLF on Windows: run pre-commit on a copy and take its output.
`odoo-bin i18n export -c /etc/odoo/odoo20.conf -d <db> <mod> -o -` in `docker compose run`.

**Don't touch:** the uncommitted fieldservice_route_account change in the main checkout (other
session; fixes 3 TestDayrouteAccount tests), found.json, geospatial/, rma/.

**Where things are:** memory notes oca-upstream-selective-port.md, deploy-field-service-fork.md
(deploy recipe); host tools /root/odoo20/ (= cs-odoo-modules ops/odoo20/).

**Bridges touched:** none.
