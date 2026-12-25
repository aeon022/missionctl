# Show HN (Entwurf, nichts gepostet). Dienstag bis Donnerstag, nur wenn an dem Tag Zeit zum Antworten ist.

**Title:** Show HN: Terminal tools that let your AI use Apple Mail, Calendar and Reminders

**URL:** https://missionctl.sh

**First comment:**

Hi HN, I'm Gerwin. I wanted my assistant to work with my mail and calendar without handing a cloud service
access to everything, so I wrote small local tools: mailctl, calctl, taskctl and a few more, in Go.

Each is a normal CLI/TUI first and an MCP server second. Data is kept in local SQLite; the model only gets
what a tool call returns (which, with a cloud model, does leave your machine, so it is not "nothing ever
leaves").

Prompt injection is the part I'm least comfortable with: a mail can contain instructions. I'd like to hear
how others limit what an agent may do after reading untrusted text.

Core is MIT and free. There is an optional one-time bundle for extra AI features.
