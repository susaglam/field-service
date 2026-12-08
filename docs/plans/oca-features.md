---
plan: fieldservice-oca-features
status: active
updated: 2026-12-08
superseded_by:
---

# OCA features taken into the 20.0 fork

Owner order 2026-12-08: "tamam ocanin yeni ozelliklerini alabilirsin" (the OCA features
listed in the 2026-12-07 audit). OCA has no 20.0 branch: each feature is ported by hand
from `upstream/18.0` (rule: memory note oca-upstream-selective-port). Branch
`feat/20.0-oca-features` (worktree E:/cs-odoo-worktrees/fs-p1).

## Items

- [x] F1 `fieldservice` 20.0.5.8.0: setting "Orders on Holidays" (OCA 96be09158) through
      the existing `_check_day_refuses_holiday` hook; report prints the equipment
      (2b994987d) and the customer signature with signer and date (7d3b0fece); the sign
      dialog offers the Auto signature from the signer's name; Orders button on the
      equipment form (7f8334ee6). Proof: `TEST_TAGS=/fieldservice`, tests
      `test_holiday_allowed_by_company_setting`, `test_order_sign`,
      `test_report_without_signature_or_equipment`, `test_order_smart_button`,
      `test_schedule_from_a_datetime_with_microseconds` — 494e1a05f
- [x] F2 `fieldservice_sale` 20.0.1.4.0 + `fieldservice_sale_stock` 20.0.1.1.2: a
      cancelled sale cancels its open orders with a note; confirmed again, lines whose
      order was cancelled get a new one (OCA 263b6f8e0, 00da9ddf7). Deviation from OCA:
      a completed order is kept, not planned anew. Proof: `test_sale_order_cancel*`,
      `test_cancel_and_confirm_again_links_the_new_transfer` — 3745b1a4c
- [x] F3 `fieldservice_appointment_confirmation` 20.0.1.0.0 (OCA 1e3861fd8): ported to
      20.0 (zoneinfo, typed config getters, Odoo's own composer, template recipients,
      customer timezone and language on the pages), MCP tools, nl + tr. Not for erp
      while `cs_appointment_fieldservice` confirms the home visits there (two links to
      the customer). Proof: `TEST_TAGS=/fieldservice_appointment_confirmation` —
      3dd4d8f59
- [ ] F4 Live: deploy F1 + F2 to erp.badkamertien.nl after the owner says yes; F3 is not
      installed.

## Değişiklik kaydı

- 2026-12-08 · plan written after F1-F3 were coded and tested locally · owner order
  above.
- 2026-12-08 · F1-F3 ticked: 35 modules installed together on the local 20.0 server, 279
  tests, only the 3 known fieldservice_route_account failures (another session's fix);
  the new tests fail on the old code (7 of them; the sale_stock one raises "Expected
  singleton" with the new sale code and the old sale_stock).
