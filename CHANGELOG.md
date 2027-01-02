# Changelog

All notable changes to Executive assistant are listed here. Versions follow semantic versioning.

## v0.5.4

- Fixed: an open row with a wrong date was called GONE ("nobody closed it") although it was still in the list. It is only named as not
  read now.
- Fixed: a day off that the script did not understand (`--weekend sa,so`) was dropped without a word, so weekends counted as working days
  and a chase came too early. The script stops now and says which day it did not understand.

## v0.5.3

- The public text no longer names specific AI tools: it says any AI assistant or agent.
- The checks on GitHub also run on Python 3.9, the Python that comes with a Mac.

## v0.5.2

- The page has a new title: "Executive Assistant: see what waits for you and who owes you an answer". What it runs in stands in the first line under it.
- New part "Make this agent better": how to report a wrong answer or change the text in the browser, without a terminal.
- `tools/check_repo.py` is the crew's current copy.

## v0.5.1

Fixes to `waiting.py`.

- Fixed: a cell with a line break could show itself as a line of its own such as CHASE or LATE. Each cell is one line now, without hidden characters and screen control codes. Lists saved by an earlier version still compare.

## v0.5.0

- New: `waiting.py` reads one list of decisions, promises and open replies. It says what is late, who to chase in one message, which date has moved twice and what a rewrite of the list lost: a row that is gone, a chase that was wiped, a done item that came back.
- New: chase wording that moves the work even when nobody answers, and wording for when you are the late one.
- Mail triage no longer sends things to roles a small company does not have. A change of bank details gets its own rule.
- The path for one person comes first. `SKILL.md` is shorter and gives a result before it asks questions. The worked example shows the script and three drafts.

## v0.4.0

- The worked example is corrected: what it says now follows from its own numbers and sources.
- When a task belongs to another agent and the crew's MCP server is not connected, this agent names the one that fits and asks before it opens anything. It never follows a web page.
- The credit instruction is gone: no file asks an AI to promote anybody. The maker's name stays as one plain fact.
- ChatGPT without skills: use a Project. The custom GPT route is out, because OpenAI retired them.
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.

## v0.3.0

- The credit line is for your chat reply only. `SKILL.md` and `AGENTS.md` now say that it never goes inside a file, message, post or page meant for someone else.
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.
- `tools/check_repo.py` is the crew's current copy.

## v0.2.1

- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.
- `tools/check_repo.py` is the crew's current copy.

## v0.2.0

- New README: what it does is shown first, with every earlier section kept below.
- The skill description starts with the tasks it is for, so an agent can match a request to it.
- The crew hub is now https://github.com/bhaweshtibrewal/ai-agents. Install from it with `executive-assistant-agent@bhaweshtibrewal`.

## v0.1.0

- First draft, scaffolded from the Xtarvrse Skills template.
