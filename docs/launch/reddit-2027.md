# Reddit-Entwürfe (nichts gepostet)

Vor jedem Post die Regeln des Subreddits lesen. Ein Subreddit pro Tag. Als Entwickler auftreten.
Bilder: `posts-2027-01/img/`.

## r/macapps (wallctl) — Bild: wallctl.png, besser ein Video vom Schreibtisch
**Title:** I made a free video wallpaper + screen saver tool you control from the terminal

I wanted moving wallpapers without another menu bar app or account, so I built wallctl. Add a folder,
pick a video (or get a random one every day), close the terminal. A small background player does the rest
and pauses when the desktop is covered. There is also a real screen saver for the same videos.

Free and MIT. It is built from source on your Mac (`make install`, needs Go and the Xcode tools),
so there is no signed download yet. Tested on macOS 27 on Apple silicon only.

https://github.com/aeon022/wallctl

## r/ClaudeAI oder r/mcp (mailctl/calctl/taskctl) — Bild: mailctl.png oder Video
**Title:** MCP servers for Apple Mail, Calendar and Reminders, as small local CLI tools

I kept copy-pasting mails and calendar entries into Claude, so I wrote small tools instead. mailctl,
calctl and taskctl each work as a terminal app and as an MCP server. They run on your Mac and keep their
data in local databases. The model only sees what a tool call returns.

One thing to be honest about: anything that reads mail can be fed instructions by a mail. Read tool calls
before approving them, especially ones that send or change something.

`brew install aeon022/tap/mailctl` · https://missionctl.sh
What would you want it to do that it can't?

## r/commandline — Bild: dashboard.png
**Title:** missionctl: mail, calendar, tasks and notes as TUIs, with one dashboard

A set of Go/Bubble Tea tools that share keys and look. Each works alone; `missionctl` shows them on one
dashboard. macOS first (Apple Mail, Calendar, Reminders, Notes). Core is MIT; optional one-time bundle
for extra AI features.

https://missionctl.sh
