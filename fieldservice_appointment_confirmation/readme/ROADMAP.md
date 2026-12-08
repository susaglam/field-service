* Worker availability relies on the worker `resource.calendar` (with a company
  fallback). Workers without any working schedule will not expose slots.
* Appointments are shown in the Field Service calendar only; they are not
  pushed to the general Odoo calendar (`calendar.event` / Meetings).
* The 20.0 port uses Odoo's own e-mail composer for the request (the 18.0
  module had a composer model of its own) and shows dates on the customer
  pages and in the e-mails in the customer's timezone.
