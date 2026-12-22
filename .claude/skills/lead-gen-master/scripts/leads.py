#!/usr/bin/env python3
"""Lead sheet helper: init | process | qa | schedule. Standard library only."""
import argparse, csv, re, sys
from datetime import date, timedelta
from urllib.parse import urlparse

COLS = """company website domain industry city country employees rating reviews phone
first_name last_name title email email_status linkedin_url source source_url
signal signal_date gap gap_evidence pain fit_score pain_score intent_score
reach_score budget_score total tier subject email_1 li_note followup_2 followup_3
followup_4 call_opener touch_1 touch_2 touch_3 touch_4 status issues""".split()
MAXES = {"fit_score": 30, "pain_score": 25, "intent_score": 20, "budget_score": 10}
ROLE = set("info sales admin support contact hello office enquiries inquiries team mail "
           "help marketing hr careers jobs billing accounts reception noreply no-reply".split())
FREE = set("gmail.com yahoo.com hotmail.com outlook.com icloud.com aol.com live.com proton.me".split())
CLICHES = ["hope this finds you", "hope this email finds", "came across your company", "synergy",
           "game-changer", "game changer", "cutting-edge", "leading agency", "just following up"]
MESSAGES = ["email_1", "li_note", "followup_2", "followup_3", "followup_4", "call_opener"]
EMAIL_RE = re.compile(r"[^@\s]+@[^@\s]+\.[A-Za-z]{2,}")
VERIFIED = ("verified", "valid", "deliverable")


def read(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return [{(k or "").strip().lower().replace(" ", "_"): (v or "").strip()
                 for k, v in r.items() if k is not None} for r in csv.DictReader(f)]


def write(path, rows):
    extra = [k for r in rows for k in r if k not in COLS]
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, COLS + list(dict.fromkeys(extra)), restval="")
        w.writeheader()
        w.writerows(rows)


def domain(value):
    if not value:
        return ""
    host = urlparse(value if "://" in value else "//" + value).netloc.lower()
    host = host.split("@")[-1].split(":")[0]
    return host[4:] if host.startswith("www.") else host


def keys(r):
    """Identifiers for one person; sharing any of them means duplicate."""
    out = set()
    firm = r.get("domain") or (r.get("company", "") + "|" + r.get("city", "")).lower()
    name = (r.get("first_name", "") + " " + r.get("last_name", "")).strip().lower()
    if r.get("email"):
        out.add(("email", r["email"]))
    if r.get("linkedin_url"):
        out.add(("li", r["linkedin_url"].lower().split("?")[0].rstrip("/")))
    if firm.strip("|") and name:
        out.add(("person", firm, name))
    if not out and firm.strip("|"):
        out.add(("firm", firm, r.get("city", "").lower()))
    return out


def number(value):
    try:
        return float(str(value).replace(",", ""))
    except ValueError:
        return None


def process(a):
    blocked_mail, blocked_dom = set(), set()
    if a.exclude:
        for r in read(a.exclude):
            if r.get("email"):
                blocked_mail.add(r["email"].lower())
            dom = domain(r.get("domain") or r.get("website"))
            if dom:
                blocked_dom.add(dom)
    seen, out, dropped = set(), [], {"duplicate": 0, "excluded": 0, "rating/reviews": 0, "no company": 0}
    for r in read(a.input):
        r["email"] = r.get("email", "").lower()
        r["domain"] = domain(r.get("domain") or r.get("website"))
        if not r.get("company"):
            dropped["no company"] += 1
            continue
        if r["email"] in blocked_mail or r["domain"] in blocked_dom:
            dropped["excluded"] += 1
            continue
        rating, reviews = number(r.get("rating")), number(r.get("reviews"))
        if (rating is not None and rating < a.min_rating) or (reviews is not None and reviews < a.min_reviews):
            dropped["rating/reviews"] += 1
            continue
        ks = keys(r)
        if ks & seen:
            dropped["duplicate"] += 1
            continue
        seen |= ks

        issues, reach = [], 0
        if r["email"]:
            if not EMAIL_RE.fullmatch(r["email"]):
                issues.append("bad email format")
            else:
                user, dom = r["email"].split("@")
                ok = r.get("email_status", "").lower() in VERIFIED
                reach = 10 if ok else 5
                if not ok:
                    issues.append("email not verified")
                if user in ROLE:
                    issues.append("role email")
                    reach -= 3
                if dom in FREE:
                    issues.append("free email")
                    reach -= 2
        else:
            issues.append("no email")
        if r.get("phone"):
            reach += 3
        if r.get("linkedin_url"):
            reach += 3
        r["reach_score"] = max(0, min(15, reach))
        total = r["reach_score"]
        for col, top in MAXES.items():
            v = number(r.get(col))
            if v is None:
                issues.append(col + " missing")
                v = 0
            elif not 0 <= v <= top:
                issues.append(f"{col} outside 0-{top}")
                v = max(0, min(top, v))
            total += v
        for col in ("first_name", "source_url"):
            if not r.get(col):
                issues.append("no " + col)
        if r.get("gap") and not r.get("gap_evidence"):
            issues.append("gap without evidence")
        r["total"] = round(total)
        r["tier"] = "A" if r["total"] >= 75 else "B" if r["total"] >= 55 else "C"
        r["status"] = r.get("status") or "new"
        r["issues"] = "; ".join(issues)
        out.append(r)
    out.sort(key=lambda r: -r["total"])
    write(a.output, out)
    print(f"{len(out)} leads kept | " + " ".join(f"{t}:{sum(r['tier'] == t for r in out)}" for t in "ABC"))
    print("dropped: " + ", ".join(f"{k} {v}" for k, v in dropped.items()))
    for r in out:
        if r["issues"]:
            print(f"  [{r['tier']}] {r['company']}: {r['issues']}")


def qa(a):
    errors = warnings = 0
    rows = [r for r in read(a.input) if r.get("tier") in ("A", "B")]
    firsts = {}
    for r in rows:
        e, w = [], []
        body = r.get("email_1", "")
        if not r.get("gap") or not r.get("gap_evidence"):
            e.append("gap or gap_evidence empty")
        if not body:
            e.append("email_1 empty")
        else:
            n = len(body.split())
            if n >= 75:
                e.append(f"email_1 is {n} words (limit: under 75)")
            if body.count("?") != 1:
                w.append(f"email_1 has {body.count('?')} questions; aim for one")
            if r.get("first_name") and r["first_name"].lower() not in body.lower():
                w.append("first name not in email_1")
            text = re.sub(r"^\s*(hi|hello|dear)\b[^,\n]*,\s*", "", body, flags=re.I)
            for field in ("company", "first_name", "city"):
                if r.get(field):
                    text = re.sub(re.escape(r[field]), "_", text, flags=re.I)
            first = re.split(r"(?<=[.!?])\s", text.strip().lower())[0]
            if first in firsts:
                e.append("first line same as " + firsts[first])
            firsts.setdefault(first, r["company"])
        if not r.get("subject"):
            e.append("subject empty")
        elif len(r["subject"].split()) > 9:
            w.append("subject over 9 words")
        if len(r.get("li_note", "")) >= 300:
            e.append("li_note is 300+ characters")
        for col in ("followup_2", "followup_3", "followup_4"):
            if not r.get(col):
                w.append(col + " empty")
        for col in ["subject"] + MESSAGES:
            t = r.get(col, "")
            if re.search(r"\[[^\]]+\]|\{[^}]+\}", t):
                e.append("unfilled placeholder in " + col)
            if re.search(r"\d+(\.\d+)?\s?(%|x\b|×)", t):
                w.append(f"number claim in {col}: confirm it is real")
            for c in CLICHES:
                if c in t.lower():
                    w.append(f'cliche "{c}" in {col}')
        errors += len(e)
        warnings += len(w)
        if e or w:
            print(f"[{r['tier']}] {r['company']}")
            for m in e:
                print("   ERROR  " + m)
            for m in w:
                print("   warn   " + m)
    print(f"checked {len(rows)} A/B leads: {errors} errors, {warnings} warnings")
    sys.exit(1 if errors else 0)


def schedule(a):
    start = date.fromisoformat(a.start)
    if start.weekday() > 4:
        sys.exit("start date is a weekend; choose a weekday, ideally Monday")
    rows, day, n = read(a.input), start, 0
    for r in rows:
        if r.get("tier") not in ("A", "B") or r.get("status") not in ("", "new"):
            continue
        if n and n % a.per_day == 0:
            day += timedelta(1)
            while day.weekday() > 4:
                day += timedelta(1)
        for i, offset in enumerate((0, 3, 7, 13), 1):
            d = day + timedelta(offset)
            while d.weekday() > 4:
                d += timedelta(1)
            r[f"touch_{i}"] = d.isoformat()
        n += 1
    write(a.input, rows)
    print(f"scheduled {n} leads, first touch {start} to {day}, {a.per_day} new per day")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    s = p.add_subparsers(dest="cmd", required=True)
    c = s.add_parser("init", help="create an empty sheet with all columns")
    c.add_argument("output")
    c = s.add_parser("process", help="normalize, dedupe, score, tier, sort")
    c.add_argument("input")
    c.add_argument("output")
    c.add_argument("--exclude", help="CSV with email and/or website/domain to skip")
    c.add_argument("--min-rating", type=float, default=3.5)
    c.add_argument("--min-reviews", type=int, default=5)
    c = s.add_parser("qa", help="check copy for A/B leads")
    c.add_argument("input")
    c = s.add_parser("schedule", help="fill the 4 touch dates in place")
    c.add_argument("input")
    c.add_argument("--start", required=True)
    c.add_argument("--per-day", type=int, default=20)
    a = p.parse_args()
    if a.cmd == "init":
        try:
            open(a.output, "x").close()
        except FileExistsError:
            sys.exit(a.output + " already exists")
        write(a.output, [])
        print("created " + a.output)
    else:
        if getattr(a, "per_day", 1) < 1:
            sys.exit("--per-day must be at least 1")
        {"process": process, "qa": qa, "schedule": schedule}[a.cmd](a)


if __name__ == "__main__":
    main()
