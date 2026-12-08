# Devam noktası — fieldservice-20-review

updated: 2026-12-08 · branch: 20.0 · written: by hand

**State (2026-12-08):** owner order "P1'i 20.0'a al ve push'la sonra sırayla devam et".

- P1 on 20.0: af3e8c0c5, 3d408fce5, be287fda5, 48fbb4ea7, bba6ec9dd. Deployed to
  erp.badkamertien.nl 2026-12-08 10:25 with safe_update_module.sh after a rehearsal on a
  copy (fieldservice 20.0.5.7.4, \_sale 1.3.2, \_stock 2.1.6, \_timesheet 1.0.2,
  \_recurring 1.2.5; 0 ERROR, 0 5xx, ~35 s downtime).
- CI on GitHub: ce24bcac2 (OCA 20.0 workflows), 24df31f65 (no warnings in the test log),
  45f58489c (demo data). Run of dd38c0b94: 219 tests, the only failures are the 3
  fieldservice_route_account tests below.
- 722aba124 fieldservice_route (OCA 1b002bfbd day-route fix, portal grants removed),
  dc5881237 OCA fixes size / equipment_stock / stage_server_action, 35a35ffec README,
  metapackage, copier, dead 18.0 migrations.
- 1a0dbf269 UX pass: 13 empty states, 3 window titles, 16 error messages, colour and
  order-size checks; nl + tr in the same commit.

**In progress:** nothing of this session. Another session holds an uncommitted
fieldservice_route_account change in the main checkout (fixes the 3 TestDayrouteAccount
tests: payment counted when the wizard reconciles).

**Next single step:** none pending in this lane; second erp deploy done 2026-12-08 13:00
(base_territory 1.0.1, fieldservice 5.7.6, \_project 1.0.7, \_recurring 1.2.6, \_sale
1.3.3, \_skill 1.0.5, \_stock 2.1.7; rehearsed on a copy, 0 ERROR, 0 5xx). erp now runs
b0ca7edcc for every installed fork module.

**Open owner decisions:**

- Decided 2026-12-08 (owner, relayed by session cs-odoo-modules-13; cs-odoo-modules plan
  T2.9.6(b)): install fieldservice_purchase + fieldservice_substatus on erp when the
  first real fitter starts working there, not now (0 workers, 0 orders).
- Port fieldservice_timeline (needs OCA web_timeline 20.0 in the addons bundle).
- OCA features: appointment confirmation link (vs cs_appointment_fieldservice),
  equipment and signature on the order report, setting to skip the holiday check, cancel
  / regenerate orders with the sale.

**Traps met this session:** Odoo 20 installs no demo data and OCA's 20.0 CI does not ask
(45f58489c). A stored compute that skips closed records left an order closed in the same
transaction without worker (722aba124 sets it at create). polib writes CRLF on Windows:
run pre-commit on a copy and take its output. A full .pot export carries terms of
optional modules: add only the changed msgids.

**Don't touch:** the uncommitted fieldservice_route_account change in the main checkout
(session field-service-52), geospatial/, rma/.

**Where things are:** memory notes oca-upstream-selective-port.md,
deploy-field-service-fork.md (deploy recipe); host tools /root/odoo20/ (=
cs-odoo-modules ops/odoo20/); worktree E:/cs-odoo-worktrees/fs-p1 (branches merged).

**Bridges touched:** none.
