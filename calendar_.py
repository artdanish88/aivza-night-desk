"""Today's and tomorrow's events from an .ics file or a private iCal link. Handles UTC times, time zones and daily / weekly repeats."""
import os, re, urllib.request, datetime as dt
try: from zoneinfo import ZoneInfo
except ImportError: ZoneInfo = None

def when(line):                                                         # DTSTART;TZID=Europe/Paris:20261225T090000 or ...T080000Z -> local time
    head, v = line.split(":", 1); v = v.strip()
    if "T" not in v: return None                                        # all-day events do not block a time
    t = dt.datetime.strptime(v[:13], "%Y%m%dT%H%M"); z = re.search(r"TZID=([^;:]+)", head)
    if v.endswith("Z"): return t.replace(tzinfo=dt.timezone.utc).astimezone().replace(tzinfo=None)
    if z and ZoneInfo:
        try: return t.replace(tzinfo=ZoneInfo(z[1].strip('"'))).astimezone().replace(tzinfo=None)
        except Exception: pass
    return t

def on(day, start, rule):                                               # does this event happen on that day?
    if start.date() == day: return True
    if not rule or day < start.date(): return False
    r = dict(x.split("=", 1) for x in rule.split(";") if "=" in x); n = int(r.get("INTERVAL", 1)); gap = (day - start.date()).days
    if "UNTIL" in r and day.strftime("%Y%m%d") > r["UNTIL"][:8]: return False
    if r.get("FREQ") == "DAILY": return gap % n == 0 and ("COUNT" not in r or gap // n < int(r["COUNT"]))
    if r.get("FREQ") == "WEEKLY":
        days = [x[-2:] for x in r.get("BYDAY", "").split(",") if x] or [["MO", "TU", "WE", "TH", "FR", "SA", "SU"][start.weekday()]]
        weeks = ((day - dt.timedelta(day.weekday())) - (start.date() - dt.timedelta(start.weekday()))).days // 7
        return ["MO", "TU", "WE", "TH", "FR", "SA", "SU"][day.weekday()] in days and weeks % n == 0 and ("COUNT" not in r or weeks // n * len(days) < int(r["COUNT"]))
    return False

def parse(raw, day):
    raw = re.sub(r"\r?\n[ \t]", "", raw); out = []
    for b in re.findall(r"BEGIN:VEVENT(.*?)END:VEVENT", raw, re.S):
        g = lambda k: next((l for l in b.splitlines() if re.match(k + "[;:]", l)), ""); v = lambda k: g(k).split(":", 1)[-1].strip()
        s = when(g("DTSTART")) if g("DTSTART") else None
        if not s or v("STATUS") == "CANCELLED": continue
        e = (when(g("DTEND")) if g("DTEND") else None) or s + dt.timedelta(hours=1); skip = {x.date() for x in (when(l) for l in b.splitlines() if l.startswith("EXDATE")) if x}
        for d, name in ((day, "today"), (day + dt.timedelta(1), "tomorrow")):
            if on(d, s, v("RRULE")) and d not in skip: out.append({"day": name, "start": s.strftime("%H:%M"), "end": e.strftime("%H:%M"), "title": v("SUMMARY").replace("\\,", ",")})
    return sorted(out, key=lambda x: (x["day"] != "today", x["start"]))

def events(day=None):
    src = os.environ.get("ICAL", "")
    if not src: return []
    raw = urllib.request.urlopen(src, timeout=30).read().decode() if src.startswith("http") else open(src, encoding="utf-8").read()
    return parse(raw, day or dt.date.today())
