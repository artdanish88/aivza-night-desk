import sys, datetime as dt; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parents[1])); import calendar_ as c
D = dt.date(2026, 12, 25); off = dt.datetime(2026, 12, 25, 9, 30, tzinfo=dt.timezone.utc).astimezone().strftime("%H:%M")
ev = lambda *l: "BEGIN:VEVENT\n" + "\n".join(l) + "\nSUMMARY:x\nEND:VEVENT\n"; first = lambda r: [(e["day"], e["start"]) for e in c.parse(r, D)]
assert first(ev("DTSTART:20261225T093000Z", "DTEND:20261225T100000Z")) == [("today", off)]                      # UTC -> local
assert first(ev("DTSTART:20261225T143000", "DTEND:20261225T154500")) == [("today", "14:30")]
assert first(ev("DTSTART:20261204T100000", "DTEND:20261204T110000", "RRULE:FREQ=WEEKLY;BYDAY=FR")) == [("today", "10:00")]
assert first(ev("DTSTART:20261211T100000", "DTEND:20261211T110000", "RRULE:FREQ=WEEKLY;INTERVAL=2")) == [("today", "10:00")]
assert first(ev("DTSTART:20261218T100000", "DTEND:20261218T110000", "RRULE:FREQ=WEEKLY;INTERVAL=2")) == []
assert first(ev("DTSTART:20261201T080000", "DTEND:20261201T083000", "RRULE:FREQ=DAILY;UNTIL=20261225T235959Z")) == [("today", "08:00")]
assert first(ev("DTSTART:20261204T100000", "DTEND:20261204T110000", "RRULE:FREQ=WEEKLY", "EXDATE:20261225T100000")) == []
assert first(ev("DTSTART;VALUE=DATE:20261225", "DTEND;VALUE=DATE:20261226")) == []
print("calendar: 8 checks passed")
