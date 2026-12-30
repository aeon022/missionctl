"""Writes the post files next to this script (absolute image paths, hence not in git).
Run, then: postctl import docs/launch/posts-2027-01   (imports as drafts, schedules nothing)"""
import os, re
base = os.path.dirname(os.path.abspath(__file__))
os.chdir(base)
P = {}
P["1-wallctl"] = ("wallctl.png", "wallctl in the terminal: cards for wallpaper and screen saver above a list of videos",
"""My wallpaper moves now.

wallctl: video wallpapers and a video screen saver for macOS, picked in the terminal. Free, MIT.

https://missionctl.sh/#wallctl""",
"""My wallpaper moves now.

I wanted video wallpapers on my Mac without another app window or account, so I built wallctl:

• add a folder (local, iCloud or Dropbox), every video in it is ready to pick
• one video for the desktop, one for the screen saver, or a random one every day
• set up in the terminal, then it runs quietly in the background

Free and MIT-licensed. You build it on your own Mac with two commands.

https://missionctl.sh/#wallctl""")
P["2-mailctl"] = ("mailctl.png", "mailctl inbox in the terminal with made-up demo mails",
"""Ask your AI what's in your inbox.

mailctl gives it Apple Mail through 7 MCP tools. Runs locally, free and open source.

brew install aeon022/tap/mailctl
https://missionctl.sh/mailctl""",
"""Ask your AI what's in your inbox.

mailctl connects Apple Mail to Claude (or any MCP client) through 7 tools: inbox, search, read, draft and more. It also works as a plain terminal mail app.

The tool runs on your Mac and keeps its database there. Your AI only gets what you ask it to look at.

Free and MIT-licensed:
brew install aeon022/tap/mailctl

https://missionctl.sh/mailctl""")
P["3-calctl"] = ("calctl.png", "calctl week view in the terminal with made-up demo events",
""""Find me two free hours this week."

calctl lets your AI read Apple Calendar and find free slots. 9 MCP tools, local, open source.

https://missionctl.sh/calctl""",
""""Find me two free hours this week."

That is the whole idea behind calctl: your AI can read Apple Calendar, find free slots and create events through 9 MCP tools. Without the AI it is a fast calendar in the terminal.

Runs on your Mac, free and MIT-licensed.

https://missionctl.sh/calctl""")
P["4-taskctl"] = ("taskctl.png", "taskctl task list in the terminal with made-up demo tasks",
"""Your reminders, readable by your AI.

taskctl: Apple Reminders, Google Tasks and Microsoft To Do in one terminal list, plus 9 MCP tools.

https://missionctl.sh/taskctl""",
"""Your reminders, readable by your AI.

taskctl puts Apple Reminders, Google Tasks and Microsoft To Do into one terminal list. Through 9 MCP tools your AI can plan your week from what is really open.

Free and MIT-licensed.

https://missionctl.sh/taskctl""")
P["5-dashboard"] = ("dashboard.png", "missionctl dashboard with cards for tasks, calendar, timer, budget, mail and posts, demo data",
"""Mail, calendar, tasks, notes, budget: one terminal dashboard, and your AI can use all of it.

missionctl. Local-first, no subscription for the core tools.

https://missionctl.sh""",
"""Mail, calendar, tasks, notes, budget: one terminal dashboard, and your AI can use all of it.

missionctl is a set of small terminal apps that work alone or together. Each one has its own MCP server, so Claude can work with your real data through tools you can read and audit.

• local-first, your data stays in local databases
• open source (MIT)
• no subscription for the core tools, optional one-time bundle for extra AI features

(Screenshot shows demo data.)

https://missionctl.sh""")
P["6-local"] = ("local.png", "terminal commands that switch missionctl to a local Ollama model",
"""AI on your own Mac, no API key.

missionctl works with Ollama: set MISSIONCTL_PROVIDER=ollama and your daily plan is written by a local model.

https://missionctl.sh""",
"""AI on your own Mac, no API key.

The AI features in missionctl also run on a local model through Ollama. Set MISSIONCTL_PROVIDER=ollama (each tool has its own variable, e.g. MAILCTL_PROVIDER) and prompts stay on your machine. Set it explicitly: if a cloud API key is in your environment, that would be picked first.

What "local" does not mean: your mail still arrives through your mail provider, and synced calendars and tasks still sync. It means no AI company gets to read them.

The daily plan is free. AI features inside the single apps are part of the optional one-time bundle.

https://missionctl.sh""")
# The Bundle discount goes in front of the closing link block; wallctl is free and gets none.
CODE = "Bundle: 30% off with code L4uNch26 until June 30, 2027."
def with_code(text):
    head, _, tail = text.rpartition("\n\n")
    return f"{head}\n\n{CODE}\n\n{tail}"
for name, (img, alt, short, long) in list(P.items()):
    if name != "1-wallctl":
        P[name] = (img, alt, with_code(short), with_code(long))
# X counts every link as 23 characters
def xlen(s): return len(re.sub(r"https?://\S+", "x" * 23, s))
for name, (img, alt, short, long) in P.items():
    for platform, text, limit in (("twitter", short, 280), ("bluesky", short, 300), ("threads", short, 500), ("linkedin", long, 3000), ("facebook", long, 3000)):
        n = xlen(text) if platform == "twitter" else len(text)
        assert n <= limit, (name, platform, n, limit)
        open(f"{name}-{platform}.md", "w").write(
            f"---\nplatform: {platform}\ntype: single\nlanguage: en\ncampaign: missionctl-2027-01\n"
            f"images: \"{base}/img/{img}\"\nalt: \"{alt}\"\n---\n{text}\n")
    print(name, "X:", xlen(short), "Bluesky:", len(short), "lang:", len(long))
