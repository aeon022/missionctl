# missionctl

Terminal tools for people who want AI to actually do things, not just talk about them.

missionctl is a suite of nine focused CLI/TUI tools for macOS. Each manages one domain — email, calendar, tasks, notes, budget, habits, time tracking, developer diary, social media — stores everything locally in SQLite, and exposes a clean MCP server so AI agents can read and write your real data.

No SaaS. No cloud. No subscriptions. Your data stays on your machine.

---

## The Suite

| Tool | What it does | MCP tools | Data source |
|------|-------------|-----------|-------------|
| [mailctl](mailctl/) | Read inbox, compose and send email | 7 | Apple Mail (AppleScript) |
| [calctl](calctl/) | Browse calendar, create events, find free slots | 9 | Apple Calendar (AppleScript) |
| [taskctl](taskctl/) | Manage tasks, sync with Apple Reminders | 9 | Apple Reminders (EventKit) |
| [notectl](notectl/) | Read and write notes, daily notes — Obsidian, Apple Notes, or Joplin | 8 | Obsidian vault, Apple Notes, or Joplin (local Data API) |
| [budgetctl](budgetctl/) | Track income & expenses, import bank CSVs, goals, subscriptions | 12 | Manual entries + bank CSV |
| [habctl](habctl/) | Track habits, streaks, AI coaching reviews | 12 | Local SQLite |
| [healthctl](healthctl/) **(preview)** | Medication planner: schedules, dose log, reminders (private data, never in search/activity) | MCP | Local SQLite (0600) |
| [investctl](investctl/) **(preview)** | Stocks/funds/ETF portfolio tracker, Stooq prices | MCP | Local SQLite |
| [receiptctl](receiptctl/) **(preview)** | Receipt scanner: read invoices (PDF/photo), check, match to budgetctl bookings, export | 6 | Local files + SQLite, on-device OCR |
| [invoicectl](invoicectl/) **(preview)** | Invoices for Austria: gap-free numbers, immutable once issued, pure-Go PDF, ledger export | 0 | Local files + SQLite, no network |
| [rolodexctl](rolodexctl/) **(preview)** | Keep in touch: Apple Contacts (read-only), wanted rhythm per person, who is overdue, last mail via mailctl | 3 | Local SQLite, no network |
| [timectl](timectl/) | Start/stop timers, weekly breakdown, invoice export | 4 | Local SQLite |
| [diaryctl](diaryctl/) | Developer diary from git history, AI-written narrative | 5 | git repos + suite DBs |
| [postctl](https://github.com/aeon022/postctl) | Schedule and publish social media posts (Instagram, Facebook, Threads, X, LinkedIn, Bluesky, …) with profiles, calendar and a scheduler service | 7 | Local SQLite + platform APIs |

> **healthctl, investctl, receiptctl, invoicectl and rolodexctl are preview versions.** They build and pass their tests, but have only been exercised with synthetic data and are not yet released: expect rough edges, and check import results (`--dry-run`) before relying on them. healthctl is a planning aid, not a medical device; investctl gives no financial advice and does no tax calculation; receiptctl and invoicectl are bookkeeping aids, not tax advice (invoicectl's rules still need a tax advisor's review).

Plus [missionctl](missionctl/), the umbrella CLI: bare `missionctl` opens a live dashboard TUI (8 cards, one per tool, with quick actions, sync-all, and an in-place agenda view), `missionctl agenda` merges today's calendar events, due tasks, and timer sessions into one timeline, `missionctl status` is the plain-text daily briefing, `missionctl doctor` checks installation/MCP registration/DB sync health, `missionctl init` is the setup wizard, `missionctl briefing` and `missionctl mailtask` connect mail, calendar and tasks (macOS), and `missionctl mcp` offers both to an AI.

All tools share the same design: a Bubbletea TUI as the default command, a Cobra CLI for scripting, JSON output on every read command, and an MCP server over stdio for AI integration.

---

## Quick Start

### Install all tools

Each tool is a standalone Go binary with no runtime dependencies.

Already in this monorepo (submodules checked out)? Install everything, including `postctl` and `missionctl` itself, in one go:

```bash
./setup.sh
```

Starting from scratch instead — clone each tool's own repo:

```bash
for repo in mailctl calctl taskctl notectl budgetctl habctl timectl diaryctl healthctl investctl receiptctl invoicectl rolodexctl postctl missionctl; do
  git clone https://github.com/aeon022/$repo && cd $repo && ./setup.sh && cd ..
done
```

Every tool's `setup.sh` builds the binary and installs it to `~/.local/bin/` — no `sudo` needed. Make sure that directory is on your `$PATH`. Run `missionctl doctor` afterwards to check installation, MCP registration, and DB sync status across the whole suite.

### Initial sync

Pull your existing data into the local SQLite caches:

```bash
mailctl sync        # inbox from Apple Mail
calctl sync         # events from Apple Calendar
taskctl sync        # tasks from Apple Reminders
notectl sync        # index your configured source(s) — Obsidian, Apple Notes, and/or Joplin
```

budgetctl needs no sync — add entries manually (`budgetctl add` or `n` in the TUI) or import a CSV export with `budgetctl import bank.csv`. postctl is self-contained.

### Wire up Claude Desktop

Add the servers to `~/Library/Application Support/Claude/claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "mailctl":   { "command": "mailctl",   "args": ["mcp"] },
    "calctl":    { "command": "calctl",    "args": ["mcp"] },
    "taskctl":   { "command": "taskctl",   "args": ["mcp"] },
    "notectl":   { "command": "notectl",   "args": ["mcp"] },
    "budgetctl": { "command": "budgetctl", "args": ["mcp"] },
    "habctl":    { "command": "habctl",    "args": ["mcp"] },
    "timectl":   { "command": "timectl",   "args": ["mcp"] },
    "diaryctl":  { "command": "diaryctl",  "args": ["mcp"] },
    "postctl":   { "command": "postctl",   "args": ["mcp"] },
    "missionctl": { "command": "missionctl", "args": ["mcp"] }
  }
}
```

Restart Claude Desktop. All 75 tools appear automatically.

---

## Cheatsheet

```
# Email
mailctl                                       Open TUI
mailctl sync                                  Sync inbox from Apple Mail
mailctl inbox [--unread] [--json]             List messages
mailctl send draft.md                         Send from Markdown file
mailctl search QUERY [--json]                 Search inbox

# Calendar
calctl                                        Open TUI
calctl sync [--days N]                        Sync from Apple Calendar
calctl list [--today] [--week] [--json]       List events
calctl add TITLE --start DT --end DT          Create event
calctl free [--from D] [--to D]               Find free slots

# Tasks
taskctl                                       Open TUI
taskctl sync                                  Sync from Apple Reminders
taskctl today [--json]                        Tasks due today + overdue
taskctl week  [--json]                        Tasks due this week
taskctl add TITLE [--due DATE] [--list NAME]  Create task
taskctl done TITLE                            Complete task
taskctl daemon --install                      Install background sync daemon

# Notes
notectl                                       Open TUI
notectl sync                                  Index configured source(s) — Obsidian, Apple Notes, Joplin
notectl daily [--open]                        Open/create today's note
notectl write TITLE [--body TEXT] [-f FOLDER] Create or update a note
notectl read  TITLE [--json]                  Read a note
notectl search QUERY [--json]                 Search notes

# Budget
budgetctl                                     Open TUI
budgetctl add DESC AMOUNT [-c CAT]            Add manual entry (neg = expense)
budgetctl import FILE [--account NAME]        Import bank CSV
budgetctl summary [--month 2026-07] [--json]  Monthly summary
budgetctl tag PATTERN --category NAME [--apply]  Create category rule
budgetctl goal set CATEGORY AMOUNT            Set monthly budget goal
budgetctl goal list [--month 2026-07]         Show goal progress
budgetctl recurring                           Detect recurring payments
budgetctl export [--year 2026] [-o FILE]      Export to CSV/JSON

# Habits
habctl                                        Open TUI
habctl add NAME [--desc TEXT]                 Add a habit
habctl check NAME                             Check in for today
habctl today                                  Today's status
habctl stats                                  Streaks & progress bars
habctl review                                 AI weekly coaching review

# Time
timectl                                       Open TUI
timectl start TASK [-p PROJECT]               Start a timer
timectl stop [-n NOTES]                       Stop running timer
timectl today [--json]                        Today's entries
timectl week [--json]                         Weekly breakdown
timectl invoice [-p PROJECT]                  Invoice export

# Diary
diaryctl                                      Open TUI (heatmap + editor)
diaryctl init PATH --name NAME                Register a git repo
diaryctl today                                Generate today's entry
diaryctl daemon start                         Auto-write daily at 17:30
diaryctl stats                                Coding stats

# Social
postctl                                       Open TUI
postctl list [--status draft] [--json]        List posts
postctl post ID [--dry-run]                   Publish immediately
postctl schedule ID --time DATETIME           Schedule a post
postctl campaign list                         List campaigns
postctl import FILE.md                        Import from Markdown

# Mission Control (all tools at once)
missionctl                                    Dashboard TUI — cards load in the background; click/double-click or 1-9 to open a tool,
                                              x quick action, s sync all, a agenda, / search, ? help
missionctl agenda                             Today's calendar + tasks + timer, one timeline
missionctl status                             Plain-text daily briefing across all 8 tools
missionctl briefing [--notify] [--out FILE] [--install 07:00]   Deadlines, events, tasks, mail, habits
missionctl mailtask SEARCH [--open] [--cal C] [--draft] [--hold] [--dry-run]   Mail to reply task
missionctl search QUERY [--per-tool 5] [--json]   Search tasks, events, notes, mail, budget, diary, time, habits at once
missionctl plan [--lang German] [--show-prompt]   AI day plan from calendar, open tasks and habits (prints only)
missionctl review [--lang German] [--show-prompt] AI weekly review across time, tasks, habits, budget, diary
missionctl log [--since 7d] [--tool T]        Activity log: what you did across the suite
missionctl notify [--dry-run] [--install]     macOS notifications: event in 10 min, streak at risk, task digest
missionctl doctor                             Check install, MCP registration, DB sync health
```

---

## MCP Tools Reference

75 tools (73 in the nine apps, 2 in `missionctl`), available to Claude once all servers are configured.

### missionctl (2)

| Tool | Description |
|------|-------------|
| `briefing` | Today across all apps |
| `mail_to_task` | Mail to reply task with calendar check; preview unless `dry_run=false` |

### mailctl (7)

| Tool | Description |
|------|-------------|
| `inbox` | List recent inbox messages with sender, subject, preview |
| `search_email` | Search by keyword across subject, sender, body |
| `email_thread` | Get all messages in a thread matched by subject |
| `send_email` | Send an email via Apple Mail — **off by default** (saves a draft unless `MAILCTL_MCP_ALLOW_SEND=1`) |
| `draft_email` | Save a composed message to Apple Mail Drafts |
| `sync_inbox` | Sync from Apple Mail into local cache |
| `awaiting_reply` | Mail that asks for something and has no answer yet (macOS) |

### calctl (9)

| Tool | Description |
|------|-------------|
| `list_events` | List events between two dates |
| `today` | Today's events |
| `this_week` | This week's events (Monday to Sunday) |
| `sync` | Sync from Apple Calendar |
| `find_free_slots` | Find free time within working hours |
| `create_event` | Create a calendar event |
| `delete_event` | Delete an event by title and date |
| `delete_events` | Delete several events (confirm=true) |
| `update_event` | Change an existing event |

### taskctl (9)

| Tool | Description |
|------|-------------|
| `today_tasks` | Tasks due today or overdue |
| `week_tasks` | Tasks due this week |
| `list_tasks` | List tasks, filter by list or status |
| `sync` | Sync from Apple Reminders |
| `create_task` | Create task with title, list, due date, notes |
| `complete_task` | Mark a task completed |
| `delete_task` | Delete a task |
| `delete_tasks` | Delete several tasks (confirm=true) |
| `find_duplicates` | Open tasks that appear more than once |

### notectl (8)

| Tool | Description |
|------|-------------|
| `list_notes` | List notes from cache (filter: folder, source) |
| `read_note` | Read full note content by title |
| `write_note` | Create or update a note in the configured source (Obsidian, Apple Notes, or Joplin) |
| `search_notes` | Keyword search across title and content |
| `sync_notes` | Sync the configured source(s) into cache — one or several at once, see `sync_sources` |
| `get_daily_note` | Get today's daily note (creates from template if missing) |
| `append_daily_note` | Append content under a named section |
| `delete_note` | Delete a note by title from the configured source — destructive |

### budgetctl (12)

| Tool | Description |
|------|-------------|
| `list_transactions` | List transactions, filter by month/category/query |
| `add_transaction` | Add a manual income/expense entry |
| `delete_transaction` | Delete a transaction by ID |
| `budget_summary` | Monthly income/expenses/net with category breakdown |
| `import_transactions` | Import from a bank CSV file |
| `tag_transactions` | Create a category rule (pattern → category) |
| `apply_category_rules` | Re-apply all rules to all transactions |
| `list_budget_goals` | Goals with current-month spending progress |
| `set_budget_goal` | Set a monthly spending limit for a category |
| `delete_budget_goal` | Remove a goal |
| `detect_recurring_payments` | Detect subscriptions and recurring charges |
| `balances` | Account balances |

### habctl (12)

| Tool | Description |
|------|-------------|
| `list_habits` | All habits with today's status and streaks |
| `check_habit` | Check in a habit for today |
| `uncheck_habit` | Undo a check-in |
| `add_habit` | Create a new habit |
| `delete_habit` | Delete a habit and its history |
| `get_habit_stats` | Streaks, completion rate, last-7-days for one habit |
| `streak_at_risk` | Habits whose streak breaks if not checked today |
| `get_weekly_summary` | Check-ins per habit for the current week |
| `get_weekly_review` | Data briefing for AI coaching review |
| `suggest_habits` | AI-powered habit suggestions |
| `add_checkin_note` | Attach a note to today's check-in |
| `list_chains` | Habit chains (habit → follow-up habit) |

### timectl (4)

| Tool | Description |
|------|-------------|
| `start_timer` | Start a timer (errors if one is running) |
| `stop_timer` | Stop the running timer |
| `get_time_log` | Entries for a date, optionally by project |
| `get_time_stats` | Aggregated statistics over the last N days |

### diaryctl (5)

| Tool | Description |
|------|-------------|
| `get_today_stats` | Today's git commit stats across registered repos |
| `get_diary_entry` | Diary entry body for a date |
| `write_diary_entry` | Save or overwrite an entry |
| `get_coding_stats` | Aggregate coding stats for the last N days |
| `list_diary_entries` | List entries with date and preview |

### postctl (7)

| Tool | Description |
|------|-------------|
| `list_posts` | List posts, filter by platform/status/campaign |
| `get_post` | Get a single post by ID with full content |
| `create_post` | Create a draft or scheduled post |
| `publish_post` | Publish a post immediately |
| `schedule_post` | Update a post's scheduled time |
| `list_campaigns` | List campaigns with post counts and status breakdown |
| `get_campaign` | Get all posts in a campaign with full content |

---

## AI Workflows

Things you can ask Claude once all nine MCP servers are connected.

**Morning briefing**

> "Summarize my unread emails, today's calendar, and tasks due today. Flag anything urgent."

`sync_inbox` → `inbox` → `today` → `today_tasks` → summary across all three.

---

**Weekly planning**

> "Review my tasks for this week, find gaps in my calendar, and suggest which tasks to slot in where."

`week_tasks` → `this_week` → `find_free_slots` → proposed schedule → optionally `create_event` per task.

---

**Meeting capture**

> "I just had a product meeting. Here are my notes: [paste]. Create tasks for all action items, write a meeting note to my vault, and draft the follow-up email."

`create_task` × N → `write_note` → `draft_email`.

---

**Launch campaign**

> "Plan a two-week Twitter campaign for our product launch on July 15. Write 10 posts and schedule them across the two weeks."

`create_post` × 10 → `schedule_post` × 10.

---

**Monthly financial review**

> "Break down last month's spending by category, compare to my budget goals, and list any subscriptions worth cancelling."

`budget_summary` → `list_budget_goals` → `detect_recurring_payments` → summary.

---

**Inbox zero**

> "Go through my unread emails. For each one, draft a reply, create a follow-up task, or flag it as safe to delete."

`inbox` → `email_thread` per message → `draft_email` or `create_task` per message.

---

**End of day**

> "Which of my streaks are at risk? Check in what I told you I did, stop my timer, and write today's diary entry."

`streak_at_risk` → `check_habit` × N → `stop_timer` → `get_today_stats` → `write_diary_entry`.

---

## Security

- **Owner-only data:** every tool starts with `umask 077` and tightens older world-readable config/data files (databases, activity log) to `0700`/`0600`. Your own `data_dir` folders are left alone.
- **MCP safety:** an AI agent that reads untrusted text (mail, web pages, shared lists) can be tricked. So **sending mail through MCP is opt-in** (`MAILCTL_MCP_ALLOW_SEND=1` in the MCP server's environment; otherwise `send_email` saves a draft), **publishing/scheduling through postctl's MCP is opt-in** (`POSTCTL_MCP_ALLOW_PUBLISH=1`), and every **delete tool needs `confirm=true`** (the model must ask you first).
- **Input hardening:** AppleScript strings are always escaped (task titles from shared lists cannot run code), `notectl` refuses note folders outside the vault, `budgetctl import_transactions` only reads CSV/TSV/TXT files.
- Report vulnerabilities privately — see each repo's `SECURITY.md` (postctl) or e-mail post@abteilung83.com.

## Themes

The suite's colors come from `missionctl-core/theme`. **By default (`terminal`) it uses your terminal's
own 16 ANSI colors**, so every tool automatically follows whatever theme the terminal runs
(Catppuccin in kitty, Solarized in iTerm2, …). To change it, create `~/.config/missionctl/theme.yaml`:

```yaml
preset: catppuccin        # terminal (default) · classic · catppuccin · dracula · gruvbox · nord
                          # · one-dark · solarized · tokyo-night
blue:                     # optional per-color overrides win over the preset
  dark: "#89b4fa"
```

`classic` is the original fixed 256-color palette; a misspelled preset name falls back to the default.
Colors available to override: `blue`, `green`, `red`, `amber`, `muted`, `subtle`, `selected_bg`,
`selected_fg`, `hover_bg`, `on_accent` (each with `light:` and `dark:`). `missionctl ui-demo --all` shows
every preset. Panel borders: `MISSIONCTL_BORDERS=rounded|sharp|none`; icons: `MISSIONCTL_ICONS=nerd`.
habctl and postctl keep their own palettes.

## New umbrella commands

Besides the dashboard, `missionctl` has four commands that work across all tools
(full reference: [`missionctl/README.md`](missionctl/README.md)):

- **`missionctl search QUERY`** — one search over tasks, calendar, notes, mail, budget,
  diary, time log and habits. notectl, mailctl and budgetctl search natively; for the
  rest the tool's `--json` list is fetched and filtered. A tool that isn't installed or
  times out (8 s) is skipped. `--per-tool N` caps hits per tool (default 5), `--json`
  prints machine-readable output. In the dashboard press `/`, type, `enter`, pick a hit
  with the arrow keys and `enter` to jump into that tool (it opens the tool, not the item).
- **`missionctl plan`** — asks the AI for a plan of the rest of today from your calendar,
  open tasks and the habits you haven't checked yet. It only prints; nothing is written
  into your tools. `--show-prompt` prints exactly what would be sent instead of calling
  the AI; `--lang German` forces the answer language (default: the language of your data).
- **`missionctl review`** — the same for a weekly review (time tracked, tasks, habits,
  budget, diary). Same `--lang` / `--show-prompt`.
- **`missionctl log`** — the suite's activity log: every tool records titles (never contents or
  amounts) when you add, complete, delete, check, start, stop, write, send or publish something.
  `--since today|yesterday|7d|YYYY-MM-DD`, `--tool`, `--json`; `--disable`/`--enable` and
  `--diary ask|auto|off` (diaryctl offers or automatically adds the day's activity to your
  diary entry). Details: [missionctl/README.md](missionctl/README.md#missionctl-log---since-window---tool-tool---json).
- **`missionctl notify`** — checks once and posts a macOS banner for: a calendar event
  starting within 10 minutes, a habit with a streak you haven't checked in after 18:00,
  and (from 09:00) a digest of tasks due or overdue. Each banner fires only once.
  `--dry-run` shows what would fire without posting. `missionctl notify --install`
  writes a LaunchAgent (`sh.missionctl.notify`, every 5 minutes) and prints the
  `launchctl load` command to activate it; `--uninstall` removes it.

`plan` and `review` use the suite's shared AI layer: `MISSIONCTL_PROVIDER` forces a
provider, otherwise the first of `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, `GEMINI_API_KEY`
is used, else a local Ollama.

**Dashboard.** Cards load in parallel in the background (the UI never freezes), the data
reloads every 30 s and whenever the terminal window regains focus. Mouse: click selects a
card, double-click opens it. `?` shows all keys. To choose and order the cards, create
`~/.config/missionctl/dashboard.yaml`:

```yaml
cards: [tasks, habits, notes]   # ids: tasks calendar timer diary budget habits notes mail
```

Unknown ids are ignored; no file (or no valid id) means all cards.

---

## Development

How to work on the suite without touching your real data. Details and a German-language
walkthrough: [`TESTING.md`](TESTING.md); a tutorial on writing TUI tests:
[`go-tutorial/testing-tuis.md`](go-tutorial/testing-tuis.md); the shared building blocks:
[`missionctl-core/README.md`](missionctl-core/README.md).

### Workflow with unpushed core changes

Every tool pins `missionctl-core` by version. While a core change isn't pushed yet, create a
`go.work` in the repo root (it is git-ignored) so the tools build against your local core:

```bash
cat > go.work <<'EOF'
go 1.26.5

use (
	./missionctl-core ./budgetctl ./calctl ./mailctl ./taskctl
	./notectl ./habctl ./timectl ./diaryctl ./missionctl ./postctl
)
EOF
```

Delete it to go back to the pinned, pushed versions (that is also what CI builds).
After you push `missionctl-core`, run `scripts/bump-core.sh`: it points every tool at core
`main`, runs `go mod tidy`, builds and tests, and commits `chore: bump missionctl-core` per
tool. It refuses to run while core has unpushed commits and never pushes.

### Scripts

| Script | What it does |
|---|---|
| `scripts/test-all.sh [tool …]` | `go vet` + `go test` for every tool (or the named ones) **in an isolated environment**: a throwaway `HOME`, and every `*_DATA_DIR`, `*_PROVIDER`, `*_API_KEY`, `*_REFRESH_TOKEN`, `*_HOST` variable (and `OLLAMA_MODEL`) unset. Always run tests through this script: a plain `go test` with e.g. `BUDGETCTL_DATA_DIR` set in your shell can point a test at your real database. |
| `scripts/dev-build.sh` | Builds all ten tools into `./.dev/bin`. Installs nothing, doesn't touch `~/.local/bin` or `~/.claude.json`. |
| `source scripts/dev-env.sh` | Switches the current shell into a sandbox: `HOME=./.dev/home`, `./.dev/bin` first on `PATH`, data-dir/API variables unset. Open a new terminal (or `exec zsh`) to leave it. |
| `scripts/first-run.sh` | Runs a plain read command of every tool in a brand-new `HOME` (needs `dev-build.sh` first) and fails on any `Error:`/panic. Catches first-run bugs such as a missing data directory. |
| `scripts/bump-core.sh` | See above. |

### Bubble Tea v2 baseline

All TUIs run on Bubble Tea v2 (`charm.land/bubbletea/v2`, `charm.land/bubbles/v2`,
`charm.land/lipgloss/v2`). Things that differ from v1 and bit us:

- **The space bar is `"space"`**, not `" "`. `case " ":` silently never matches; use
  `case "space":` (a space press has `Text: " "`, but `String()` returns `"space"`).
- **A `textinput` without a width clips its placeholder to one character.** Always call
  `SetWidth(n)` when you create one.
- **Lip Gloss v2 always emits ANSI**, also when stdout is a pipe or `NO_COLOR` is set. For
  plain CLI output (not the TUI) write through a `colorprofile` writer, e.g.
  `colorprofile.NewWriter(os.Stdout, os.Environ())`, which strips or downsamples it.
- **`Width()`/`Height()` include the border.** `Style.Border(...).Width(10)` renders 10
  columns; v1 rendered 12 (width excluded the border), so add the border size when you
  want the old outer size.
- `View()` returns `tea.View`; alt-screen, mouse mode and focus reporting are fields of
  that view (`v.AltScreen`, `v.MouseMode`, `v.ReportFocus`), not program options. Key
  messages are `tea.KeyPressMsg`, and mouse input is split into click, wheel and motion
  messages.

---

## Design Principles

**Local-first.** All data lives in SQLite on your machine. Nothing is sent to external servers except when you explicitly publish (postctl) or send (mailctl).

**Markdown in, JSON out.** AI writes Markdown; tools parse and execute it. Every read command returns JSON so AI can process the output directly.

**One binary per tool.** Each tool compiles to a single static Go binary with no runtime dependencies — no Docker, no Node, no Python. Copy it anywhere and it works.

**MCP-native.** Every tool implements the Model Context Protocol over stdio. Plug into Claude Desktop, any MCP-compatible client, or your own pipelines.

**Consistent UX.** All TUIs share the same color palette, key conventions (`j/k` navigate, `/` search, `s` sync, `d` delete, `q` quit), and helpbar layout. Learn one, know all nine.

---

## Tech Stack

| Component | Library |
|-----------|---------|
| Language | Go 1.26+ (see each `go.mod`) |
| TUI | [Bubble Tea v2](https://github.com/charmbracelet/bubbletea) (`charm.land/bubbletea/v2`, `bubbles/v2`) |
| CLI | [Cobra](https://github.com/spf13/cobra) |
| Styling | [Lip Gloss v2](https://github.com/charmbracelet/lipgloss) (`charm.land/lipgloss/v2`) |
| Storage | SQLite via `modernc.org/sqlite` (pure Go, no CGo) |
| MCP | `github.com/mark3labs/mcp-go` |
| macOS bridge | AppleScript + Swift EventKit |

**Requirements:** macOS for mailctl, calctl, taskctl (AppleScript/EventKit) and the notification/daemon features of habctl and diaryctl. notectl, budgetctl, timectl also work on Linux.

---

## Architecture

```
Apple Mail / Calendar / Reminders
        │ AppleScript / EventKit
        ▼
   Local SQLite cache  ◄──── bank CSV (budgetctl)
        │                    Obsidian vault / Apple Notes / Joplin (notectl)
   ┌────┴──────────┐         Markdown files (postctl)
   │               │
  TUI           MCP server (stdio)
(Bubble Tea)        │
                    ▼
             Claude Desktop /
             any MCP client
```

Each tool maintains its own SQLite database. The TUI and MCP server share the same file via WAL mode — both can run simultaneously without conflicts.
