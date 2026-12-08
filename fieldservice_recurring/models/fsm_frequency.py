# Copyright (C) 2019 Brian McMaster, Open Source Integrators
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

import pytz
from dateutil.rrule import (
    DAILY,
    FR,
    MO,
    MONTHLY,
    SA,
    SU,
    TH,
    TU,
    WE,
    WEEKLY,
    YEARLY,
    rrule,
)

from odoo import api, fields, models
from odoo.exceptions import UserError

WEEKDAYS = {"mo": MO, "tu": TU, "we": WE, "th": TH, "fr": FR, "sa": SA, "su": SU}

FREQUENCIES = {"yearly": YEARLY, "monthly": MONTHLY, "weekly": WEEKLY, "daily": DAILY}

FREQUENCY_SELECT = [
    ("yearly", "Yearly"),
    ("monthly", "Monthly"),
    ("weekly", "Weekly"),
    ("daily", "Daily"),
]


class FSMFrequency(models.Model):
    _name = "fsm.frequency"
    _description = "Frequency Rule for Field Service Orders"
    _inherit = ["mail.thread"]

    name = fields.Char(required=True)
    active = fields.Boolean(default=True)
    interval = fields.Integer(
        string="Repeat Every",
        help="The number of intervals between events",
        default=1,
        required=True,
        tracking=True,
    )
    interval_type = fields.Selection(
        FREQUENCY_SELECT,
        required=True,
        tracking=True,
        help="Unit in which this rule repeats: Daily, Weekly, Monthly or Yearly. "
        "Together with Repeat Every it sets the rhythm, e.g. Repeat Every 2 with "
        "Weekly gives a visit every two weeks, and 1 with Yearly an annual boiler "
        "service.",
    )
    is_exclusive = fields.Boolean(
        string="Exclusive Rule?",
        help="""Checking this box will make this an exclusive rule. Exclusive
            rules prevent the configured days from being a schedule option""",
    )
    company_id = fields.Many2one(
        "res.company",
        "Company",
        help="Technical: company this frequency rule belongs to; with several "
        "companies, users only see rules of their own companies or rules without a "
        "company.",
    )
    use_bymonthday = fields.Boolean(
        string="Use Day of Month",
        help="""When selected you will be able to specify which calendar day
            of the month the event occurs on""",
    )
    month_day = fields.Integer(
        string="Day of Month",
        tracking=True,
        help="Calendar day, 1 to 31, on which the order falls when Use Day of Month "
        "is on. Example: 15 with a Monthly rule gives the 15th of every month. Months "
        "that lack the day are skipped, so 31 skips April.",
    )

    use_byweekday = fields.Boolean(
        string="Use Days of Week",
        help="""When selected you will be able to choose which days of the
            week the scheduler will include (or exclude if Exclusive rule)""",
    )
    mo = fields.Boolean(
        "Monday",
        help="When Use Days of Week is on, tick this to let the rule fall on Mondays; "
        "in an exclusive rule, Mondays are left out instead. Example: Weekly with "
        "Monday and Thursday ticked gives two visits every week.",
    )
    tu = fields.Boolean(
        "Tuesday",
        help="When Use Days of Week is on, tick this to let the rule fall on "
        "Tuesdays; in an exclusive rule, Tuesdays are left out instead. Example: "
        "Monthly with Tuesday ticked and position 1 gives the first Tuesday of each "
        "month.",
    )
    we = fields.Boolean(
        "Wednesday",
        help="When Use Days of Week is on, tick this to let the rule fall on "
        "Wednesdays; in an exclusive rule, Wednesdays are left out instead. Example: "
        "Repeat Every 2, Weekly, with Wednesday ticked gives a visit every other "
        "Wednesday.",
    )
    th = fields.Boolean(
        "Thursday",
        help="When Use Days of Week is on, tick this to let the rule fall on "
        "Thursdays; in an exclusive rule, Thursdays are left out instead. Example: "
        "Weekly with Monday and Thursday ticked gives two visits every week.",
    )
    fr = fields.Boolean(
        "Friday",
        help="When Use Days of Week is on, tick this to let the rule fall on Fridays; "
        "in an exclusive rule, Fridays are left out instead. Example: Monthly with "
        "Friday ticked and position -1 gives the last Friday of each month.",
    )
    sa = fields.Boolean(
        "Saturday",
        help="When Use Days of Week is on, tick this to let the rule fall on "
        "Saturdays; in an exclusive rule, Saturdays are left out instead. Example: an "
        "exclusive Daily rule with Saturday and Sunday ticked drops orders that would "
        "fall in the weekend.",
    )
    su = fields.Boolean(
        "Sunday",
        help="When Use Days of Week is on, tick this to let the rule fall on Sundays; "
        "in an exclusive rule, Sundays are left out instead. Example: an exclusive "
        "Daily rule with Saturday and Sunday ticked drops orders that would fall in "
        "the weekend.",
    )

    use_bymonth = fields.Boolean(
        string="Use Months",
        help="Limit this rule to the months ticked below; dates in other months are "
        "skipped. In an exclusive rule the ticked months are left out instead. "
        "Example: a Weekly rule with April to September ticked plans outdoor work in "
        "those months only.",
    )
    jan = fields.Boolean(
        "January",
        help="When Use Months is on, tick this to let the rule fall in January; "
        "unticked months are skipped, and in an exclusive rule the ticked months are "
        "left out instead. Example: an exclusive Daily rule with only January ticked "
        "pauses visits in January.",
    )
    feb = fields.Boolean(
        "February",
        help="When Use Months is on, tick this to let the rule fall in February; "
        "unticked months are skipped, and in an exclusive rule the ticked months are "
        "left out instead. Example: Yearly with only February ticked gives one visit "
        "each February.",
    )
    mar = fields.Boolean(
        "March",
        help="When Use Months is on, tick this to let the rule fall in March; "
        "unticked months are skipped, and in an exclusive rule the ticked months are "
        "left out instead. Example: Yearly with only March ticked plans the annual "
        "boiler service each March.",
    )
    apr = fields.Boolean(
        "April",
        help="When Use Months is on, tick this to let the rule fall in April; "
        "unticked months are skipped, and in an exclusive rule the ticked months are "
        "left out instead. Example: Weekly with April to September ticked plans "
        "outdoor work in those months only.",
    )
    may = fields.Boolean(
        help="When Use Months is on, tick this to let the rule fall in May; unticked "
        "months are skipped, and in an exclusive rule the ticked months are left out "
        "instead. Example: Yearly with May and November ticked gives two visits a "
        "year."
    )
    jun = fields.Boolean(
        "June",
        help="When Use Months is on, tick this to let the rule fall in June; unticked "
        "months are skipped, and in an exclusive rule the ticked months are left out "
        "instead. Example: Weekly with April to September ticked plans outdoor work "
        "in those months only.",
    )
    jul = fields.Boolean(
        "July",
        help="When Use Months is on, tick this to let the rule fall in July; unticked "
        "months are skipped, and in an exclusive rule the ticked months are left out "
        "instead. Example: an exclusive Daily rule with July and August ticked pauses "
        "visits during the summer shutdown.",
    )
    aug = fields.Boolean(
        "August",
        help="When Use Months is on, tick this to let the rule fall in August; "
        "unticked months are skipped, and in an exclusive rule the ticked months are "
        "left out instead. Example: an exclusive Daily rule with July and August "
        "ticked pauses visits during the summer shutdown.",
    )
    sep = fields.Boolean(
        "September",
        help="When Use Months is on, tick this to let the rule fall in September; "
        "unticked months are skipped, and in an exclusive rule the ticked months are "
        "left out instead. Example: Yearly with only September ticked plans a heating "
        "check before winter.",
    )
    oct = fields.Boolean(
        "October",
        help="When Use Months is on, tick this to let the rule fall in October; "
        "unticked months are skipped, and in an exclusive rule the ticked months are "
        "left out instead. Example: Yearly with only October ticked plans a heating "
        "check before winter.",
    )
    nov = fields.Boolean(
        "November",
        help="When Use Months is on, tick this to let the rule fall in November; "
        "unticked months are skipped, and in an exclusive rule the ticked months are "
        "left out instead. Example: Yearly with May and November ticked gives two "
        "visits a year.",
    )
    dec = fields.Boolean(
        "December",
        help="When Use Months is on, tick this to let the rule fall in December; "
        "unticked months are skipped, and in an exclusive rule the ticked months are "
        "left out instead. Example: an exclusive Daily rule with only December ticked "
        "pauses visits in December.",
    )

    use_setpos = fields.Boolean(
        string="Use Position",
        help="Keep only one occurrence per period instead of all, chosen with By "
        "Position. Example: Monthly with Monday to Friday ticked and position -1 "
        "gives the last working day of each month; position 1 gives the first.",
    )
    set_pos = fields.Integer(
        string="By Position",
        help="""Specify an occurrence number, positive or negative,
            corresponding to the nth occurrence of the rule inside
            the frequency period. For example, -1 if combined with a
            'Monthly' frequency, and a weekday of (MO, TU, WE, TH, FR),
            will result in the last work day of every month.""",
    )

    @api.constrains("set_pos")
    def _check_set_pos(self):
        for rec in self:
            if rec.use_setpos:
                if not (-366 < rec.set_pos < 366):
                    raise UserError(
                        self.env._(
                            "By Position must be between -365 and 365, e.g. 1 for the "
                            "first matching day of the period and -1 for the last; "
                            "it is %(position)s.",
                            position=rec.set_pos,
                        )
                    )

    @api.constrains("month_day")
    def _check_month_day(self):
        for rec in self:
            if rec.use_bymonthday:
                if not (1 <= rec.month_day <= 31):
                    raise UserError(
                        self.env._(
                            "Day of Month must be between 1 and 31; it is %(day)s. "
                            "A month without that day is skipped (31 runs in seven "
                            "months only).",
                            day=rec.month_day,
                        )
                    )

    def _get_rrule(self, dtstart=None, until=None, tz=None):
        self.ensure_one()
        freq = FREQUENCIES[self.interval_type]
        # localize dtstart and until to user timezone
        tz = pytz.timezone(
            tz or self.env.context.get("tz", None) or self.env.user.tz or "UTC"
        )

        if dtstart:
            dtstart = pytz.timezone("UTC").localize(dtstart).astimezone(tz)
        if until:
            until = pytz.timezone("UTC").localize(until).astimezone(tz)
            # We force until in the starting timezone to avoid incoherent results
            until = tz.normalize(until.replace(tzinfo=dtstart.tzinfo))

        return (
            # Replace original timezone with current date timezone
            # without changing the time and force it back to UTC,
            # this will keep the same final time even in case of
            # daylight saving time change
            #
            # for instance recurring weekly
            # from 2022-03-21 15:00:00+01:00 to 2022-04-11 15:30:00+02:00
            # will give:
            #
            # utc naive -> datetime timezone aware
            # 2022-03-21 14:00:00 -> 2022-03-21 15:00:00+01:00
            # 2022-03-28 13:00:00 -> 2022-03-28 15:00:00+02:00
            date.replace(tzinfo=tz.normalize(date).tzinfo)
            .astimezone(pytz.UTC)
            .replace(tzinfo=None)
            for date in rrule(
                freq,
                interval=self.interval,
                dtstart=dtstart,
                until=until,
                byweekday=self._byweekday(),
                bymonth=self._bymonth(),
                bymonthday=self._bymonthday(),
                bysetpos=self._bysetpos(),
            )
        )

    def _byweekday(self):
        """
        Checks day of week booleans and builds the value for rrule parameter
        @returns: {list} byweekday: list of WEEKDAY values used for rrule
        """
        self.ensure_one()
        if not self.use_byweekday:
            return None
        weekdays = ["mo", "tu", "we", "th", "fr", "sa", "su"]
        byweekday = [WEEKDAYS[field] for field in weekdays if self[field]]
        return byweekday

    def _bymonth(self):
        """
        Checks month booleans and builds the value for rrule parameter
        @returns: {list} bymonth: list of integers used for rrule
        """
        self.ensure_one()
        if not self.use_bymonth:
            return None
        months = [
            "jan",
            "feb",
            "mar",
            "apr",
            "may",
            "jun",
            "jul",
            "aug",
            "sep",
            "oct",
            "nov",
            "dec",
        ]
        return [months.index(field) + 1 for field in months if self[field]]

    def _bymonthday(self):
        self.ensure_one()
        if not self.use_bymonthday:
            return None
        return self.month_day

    def _bysetpos(self):
        self.ensure_one()
        if not self.use_setpos or self.set_pos == 0:
            return None
        return self.set_pos
