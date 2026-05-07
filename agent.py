"""
smart_reminder.py — Smart Task Reminder Generator
Reads tasks from a CSV and produces a prioritized reminder schedule.
"""

import csv
import json
import argparse
import sys
from datetime import datetime, timedelta, date
from collections import defaultdict

# ──────────────────────────────────────────────
# CONFIG
# ──────────────────────────────────────────────

PRIORITY_RULES = {
    "critical": [14, 7, 3, 1, 0],
    "high":     [7, 3, 1, 0],
    "medium":   [3, 1],
    "low":      [1],
}

VALID_PRIORITIES = set(PRIORITY_RULES.keys())

# Terminal colors (degrade gracefully on Windows)
try:
    import os
    _COLOR = os.name != "nt" or "ANSICON" in os.environ
except Exception:
    _COLOR = False

def _c(code, text):
    return f"\033[{code}m{text}\033[0m" if _COLOR else text

RED    = lambda t: _c("31", t)
YELLOW = lambda t: _c("33", t)
GREEN  = lambda t: _c("32", t)
CYAN   = lambda t: _c("36", t)
BOLD   = lambda t: _c("1",  t)


# ──────────────────────────────────────────────
# PARSING & VALIDATION
# ──────────────────────────────────────────────

def parse_date(s, row_num=None):
    try:
        return datetime.strptime(s.strip(), "%Y-%m-%d").date()
    except ValueError:
        loc = f" (row {row_num})" if row_num else ""
        raise ValueError(f"Invalid date '{s}'{loc}. Expected YYYY-MM-DD.")


def validate_task(row, row_num):
    errors = []

    task_name = row.get("task", "").strip()
    if not task_name:
        errors.append("Missing 'task' field.")

    deadline_str = row.get("deadline", "").strip()
    deadline = None
    if not deadline_str:
        errors.append("Missing 'deadline' field.")
    else:
        try:
            deadline = parse_date(deadline_str, row_num)
        except ValueError as e:
            errors.append(str(e))

    priority = row.get("priority", "").strip().lower()
    if priority not in VALID_PRIORITIES:
        errors.append(
            f"Unknown priority '{priority}'. Valid: {', '.join(sorted(VALID_PRIORITIES))}."
        )

    return errors, task_name, deadline, priority


# ──────────────────────────────────────────────
# CORE LOGIC
# ──────────────────────────────────────────────

def generate_reminder_dates(deadline, priority):
    days_before = PRIORITY_RULES.get(priority, [])
    seen = set()
    dates = []
    for d in days_before:
        r = deadline - timedelta(days=d)
        if r >= date.today() and r not in seen:
            seen.add(r)
            dates.append(r)
    return dates


def read_tasks(path):
    tasks = []
    skipped = 0

    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)

        if reader.fieldnames is None:
            print(RED("ERROR: CSV file is empty or has no header row."))
            sys.exit(1)

        required = {"task", "deadline", "priority"}
        missing_cols = required - {h.strip().lower() for h in reader.fieldnames}
        if missing_cols:
            print(RED(f"ERROR: CSV missing required columns: {', '.join(missing_cols)}"))
            sys.exit(1)

        for i, row in enumerate(reader, start=2):
            errors, task_name, deadline, priority = validate_task(row, i)

            if errors:
                print(YELLOW(f"⚠  Row {i} skipped — {'; '.join(errors)}"))
                skipped += 1
                continue

            is_overdue = deadline < date.today()
            if is_overdue:
                print(YELLOW(f"⚠  '{task_name}' deadline {deadline} is in the past — included but no reminders generated."))

            tasks.append({
                "task":     task_name,
                "deadline": deadline,
                "priority": priority,
                "context":  row.get("context", "").strip(),
                "overdue":  is_overdue,
            })

    if skipped:
        print(YELLOW(f"\n{skipped} row(s) skipped due to validation errors.\n"))

    return tasks


def build_reminders(tasks):
    reminders = []

    for t in tasks:
        if t["overdue"]:
            continue

        dates = generate_reminder_dates(t["deadline"], t["priority"])
        days_until = (t["deadline"] - date.today()).days

        for r_date in dates:
            delta = (t["deadline"] - r_date).days
            if delta == 0:
                urgency = "⚡ DUE TODAY"
            elif delta == 1:
                urgency = "🔴 Due tomorrow"
            elif delta <= 3:
                urgency = "🟠 Due very soon"
            elif delta <= 7:
                urgency = "🟡 Coming up"
            else:
                urgency = "🟢 Upcoming"

            reminders.append({
                "task":       t["task"],
                "context":    t["context"],
                "priority":   t["priority"],
                "deadline":   t["deadline"].isoformat(),
                "remind_on":  r_date.isoformat(),
                "days_until_deadline": days_until,
                "urgency":    urgency,
                "message":    f"Reminder: '{t['task']}' is due on {t['deadline']}. [{urgency}]",
            })

    reminders.sort(key=lambda r: (r["remind_on"], r["priority"]))
    return reminders


# ──────────────────────────────────────────────
# OUTPUT
# ──────────────────────────────────────────────

def write_json(reminders, path):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(reminders, f, indent=2)


def write_txt(reminders, tasks, path):
    today = date.today()
    overdue = [t for t in tasks if t["overdue"]]

    with open(path, "w", encoding="utf-8") as f:
        f.write("Smart Reminder Schedule\n")
        f.write("=" * 50 + "\n")
        f.write(f"Generated: {today.isoformat()}\n")
        f.write(f"Total reminders: {len(reminders)}\n\n")

        if overdue:
            f.write("─── OVERDUE TASKS ───\n")
            for t in overdue:
                f.write(f"  ✗ [{t['priority'].upper()}] {t['task']} — was due {t['deadline']}\n")
            f.write("\n")

        # Group by date
        by_date = defaultdict(list)
        for r in reminders:
            by_date[r["remind_on"]].append(r)

        for remind_date in sorted(by_date.keys()):
            f.write(f"── {remind_date} ──\n")
            for r in by_date[remind_date]:
                f.write(f"  {r['urgency']}  [{r['priority'].upper()}] {r['task']}\n")
                f.write(f"    Deadline: {r['deadline']}\n")
                if r["context"]:
                    f.write(f"    Context:  {r['context']}\n")
            f.write("\n")


def print_summary(reminders, tasks):
    today = date.today()
    overdue = [t for t in tasks if t["overdue"]]
    due_today = [r for r in reminders if r["remind_on"] == today.isoformat()]

    print(BOLD("\n📋 Smart Reminder Summary"))
    print("─" * 35)
    print(f"  Tasks loaded:      {len(tasks)}")
    print(f"  Overdue tasks:     {RED(str(len(overdue)))}")
    print(f"  Total reminders:   {len(reminders)}")
    print(f"  Due today:         {YELLOW(str(len(due_today)))}")

    by_priority = defaultdict(int)
    for r in reminders:
        by_priority[r["priority"]] += 1
    print("\n  By priority:")
    for p in ["critical", "high", "medium", "low"]:
        count = by_priority.get(p, 0)
        if count:
            print(f"    {p.capitalize():10} {count} reminder(s)")

    print()


# ──────────────────────────────────────────────
# CLI
# ──────────────────────────────────────────────

def parse_args():
    parser = argparse.ArgumentParser(
        description="Smart Task Reminder Generator",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
CSV format (required columns):  task, deadline, priority
Optional column:                context

Priority levels: critical, high, medium, low
Deadline format: YYYY-MM-DD

Example:
  python smart_reminder.py --input my_tasks.csv --json out.json --txt out.txt
        """
    )
    parser.add_argument("--input",  default="tasks.csv",     help="Path to input CSV (default: tasks.csv)")
    parser.add_argument("--json",   default="reminders.json", help="Path for JSON output")
    parser.add_argument("--txt",    default="reminders.txt",  help="Path for text output")
    parser.add_argument("--quiet",  action="store_true",      help="Suppress summary output")
    return parser.parse_args()


def main():
    args = parse_args()

    print(CYAN(BOLD("🔔 Smart Reminder Generator\n")))

    tasks = read_tasks(args.input)
    if not tasks:
        print(RED("No valid tasks found. Exiting."))
        sys.exit(1)

    reminders = build_reminders(tasks)

    write_json(reminders, args.json)
    write_txt(reminders, tasks, args.txt)

    if not args.quiet:
        print_summary(reminders, tasks)

    print(GREEN(f"✔  JSON  → {args.json}"))
    print(GREEN(f"✔  Text  → {args.txt}"))


if __name__ == "__main__":
    main()