# 🔔 Smart Task Reminder Generator

> A lightweight CLI tool that turns a simple CSV of tasks into a prioritized, multi-day reminder schedule — exported as JSON and human-readable text.

---

## 📌 What It Does

You have a list of tasks with deadlines. This tool reads them and automatically generates reminders based on each task's priority — so a **critical** task gets reminders 14, 7, 3, 1 days before and on the day itself, while a **low** priority task just gets a nudge the day before.

No database. No external services. Just a CSV in, structured reminders out.

---

## ✨ Features

- 📅 **Priority-based reminder scheduling** — critical, high, medium, low
- ⚠️ **Validation with helpful errors** — bad dates, missing fields, unknown priorities
- 🔴 **Overdue task detection** — flags past-deadline tasks without crashing
- 🎨 **Colorized terminal output** — urgency indicators and summary stats
- 📁 **Dual output** — JSON for programmatic use, plain text for humans
- 🛠️ **CLI flags** — custom input/output paths, quiet mode
- 🔁 **Deduplication** — no duplicate reminders on the same day

---

## 🚀 Quick Start

### 1. Clone the repo

```bash
git clone https://github.com/crevatec/smart-reminder.git
cd smart-reminder
```

### 2. Prepare your `tasks.csv`

```csv
task,deadline,priority,context
Submit tax return,2025-04-15,critical,Use accountant portal
Review Q2 report,2025-04-20,high,Share with team after
Buy birthday gift,2025-04-18,medium,
Call dentist,2025-04-25,low,
```

**Required columns:** `task`, `deadline`, `priority`  
**Optional column:** `context`

### 3. Run it

```bash
python smart_reminder.py
```

Or with custom paths:

```bash
python smart_reminder.py --input my_tasks.csv --json output/reminders.json --txt output/reminders.txt
```

---

## 🧩 Priority Rules

| Priority   | Reminder Days Before Deadline        |
|------------|--------------------------------------|
| `critical` | 14, 7, 3, 1, 0 (day of)             |
| `high`     | 7, 3, 1, 0                          |
| `medium`   | 3, 1                                |
| `low`      | 1                                   |

---

## 📂 Output

### `reminders.json`
```json
[
  {
    "task": "Submit tax return",
    "context": "Use accountant portal",
    "priority": "critical",
    "deadline": "2025-04-15",
    "remind_on": "2025-04-01",
    "days_until_deadline": 14,
    "urgency": "🟢 Upcoming",
    "message": "Reminder: 'Submit tax return' is due on 2025-04-15. [🟢 Upcoming]"
  }
]
```

### `reminders.txt`
```
Smart Reminder Schedule
==================================================
Generated: 2025-03-25
Total reminders: 12

── 2025-04-01 ──
  🟢 Upcoming  [CRITICAL] Submit tax return
    Deadline: 2025-04-15
    Context:  Use accountant portal
```

---

## ⚙️ CLI Options

| Flag        | Default            | Description                          |
|-------------|--------------------|--------------------------------------|
| `--input`   | `tasks.csv`        | Path to input CSV file               |
| `--json`    | `reminders.json`   | Path for JSON output                 |
| `--txt`     | `reminders.txt`    | Path for plain text output           |
| `--quiet`   | off                | Suppress summary stats in terminal   |

---

## 📋 Requirements

- Python 3.7+
- No external dependencies — uses only the standard library

---

## 🗂️ Project Structure

```
smart-reminder/
├── smart_reminder.py   # Main script
├── tasks.csv           # Your task input (you create this)
├── reminders.json      # Generated output
├── reminders.txt       # Generated output
└── README.md
```

---

## 💡 Use Cases

- Personal productivity and deadline tracking
- Team task handoffs — share the generated `.txt` file
- Feed `reminders.json` into a notification system (email, Slack webhook, cron job)
- Pre-process data for calendar apps

---

## 🔮 Possible Extensions

- [ ] Send reminders via email (SMTP) or Slack webhook
- [ ] Google Calendar / iCal export
- [ ] Recurring task support
- [ ] Web UI or TUI dashboard
- [ ] `--dry-run` flag to preview without writing files

---

## 📄 License

MIT — free to use, modify, and distribute.

---

## 🙋 Contributing

PRs welcome! Please open an issue first to discuss major changes.