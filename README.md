<p align="center">
  <a href="https://www.sinnon.net"><img src=".github/logo.svg" width="84" height="84" alt="SINNON.NET AGI"></a>
</p>

<h1 align="center">Hello (Python)</h1>

<p align="center"><b>See everything a module can do, in one small Python module: tools for the agent, a setting, events that start automations, notices and a page of its own.</b></p>

<p align="center">
  <a href="../../actions/workflows/ci.yml"><img src="../../actions/workflows/ci.yml/badge.svg" alt="Tests"></a>
  <img src="https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white" alt="Python">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue" alt="MIT license"></a>
  <a href="https://www.sinnon.net"><img src="https://img.shields.io/badge/for-SINNON.NET%20AGI-1f5fbf?logo=data:image/svg%2bxml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNiAyNiI+PGRlZnM+PHJhZGlhbEdyYWRpZW50IGlkPSJjb3JlIiBjeD0iNTAlIiBjeT0iNTAlIiByPSI1MCUiPjxzdG9wIG9mZnNldD0iMCIgc3RvcC1jb2xvcj0iI2ZmZmZmZiIvPjxzdG9wIG9mZnNldD0iLjM1IiBzdG9wLWNvbG9yPSIjOWZkMGZmIi8+PHN0b3Agb2Zmc2V0PSIxIiBzdG9wLWNvbG9yPSIjNGQ5ZmZmIiBzdG9wLW9wYWNpdHk9IjAiLz48L3JhZGlhbEdyYWRpZW50PjwvZGVmcz48cGF0aCBmaWxsPSIjZTlmMWZmIiBzdHJva2U9IiMwMDAwMDAzZCIgc3Ryb2tlLXdpZHRoPSIuMzUiIHN0cm9rZS1saW5lam9pbj0icm91bmQiIGQ9Ik0xMyAuMyAyNCA2LjY1IDEzIDEzIDIgNi42NVoiLz48cGF0aCBmaWxsPSIjMGExNDI2IiBkPSJNMiAxOS4zNSAxMyAyNS43IDEzIDEzIDIgNi42NVoiLz48cGF0aCBmaWxsPSIjMWY1ZmJmIiBkPSJNMjQgMTkuMzUgMTMgMjUuNyAxMyAxMyAyNCA2LjY1WiIvPjxwYXRoIGZpbGw9Im5vbmUiIHN0cm9rZT0iIzRkOWZmZiIgc3Ryb2tlLXdpZHRoPSIuNyIgZD0iTTQuMiA5LjZ2Ni44TTYuNiAxMXY2LjhNOC45IDEyLjR2Ni44TTE3LjEgMTIuNHY2LjhNMTkuNCAxMXY2LjhNMjEuOCA5LjZ2Ni44IiBvcGFjaXR5PSIuNTUiLz48Y2lyY2xlIGN4PSIxMyIgY3k9IjEzIiByPSI1IiBmaWxsPSJ1cmwoI2NvcmUpIi8+PGNpcmNsZSBjeD0iMTMiIGN5PSIxMyIgcj0iMS42IiBmaWxsPSIjZmZmIi8+PC9zdmc+Cg==" alt="For SINNON.NET AGI"></a>
</p>

<p align="center">
  <a href="https://www.sinnon.net"><b>sinnon.net</b></a> ·
  <a href="https://www.sinnon.net/support">Request a module or a feature</a> ·
  <a href="https://www.sinnon.net/support">Something does not work</a>
</p>

A finished example module for SINNON.NET AGI, in Python with the standard
library only: no `pip install`. It shows everything a module can do:

- three **tools** for the agent: `get_time`, `save_note`, `list_notes`
  (notes are kept in `notes.txt` in its data folder);
- a **setting**, `greeting`, that `get_time` uses;
- an **event**, `note_saved`, it sends the AGI when a note is saved, so an
  automation can start on it;
- a **notice** it sends when you press **Save and tell me**;
- a **page** of its own (`/ui/`), shown on its page in the AGI's window:
  your notes, and a box to add one.

Copy it to start your own. Each file has one job,
the parts depend on small interfaces, and only `main.py` wires the real
ones together, so every part can be tested with fakes.

Needs Python 3.10 or newer.

## Add it to your AGI

- In the AGI: **Modules** → **+** → **Get a module…** → this folder. Tick
  **I am making it** to run it from here while you edit it.
- Or on GitHub: **Use this template**, then in the AGI **Modules** → **+**
  → **Get a module…** → your repository (or your clone's folder).

Approve what it asks for. The AGI starts `run`, waits for `/health`, and
shows its log and settings on its page. After a code change, press
**Rebuild** (or restart it).

## Layout

```
main.py               composition root: makes the parts and wires them together
module.json           what the AGI reads: id, run, ui, settings, events
app/
  config.py           Config: the environment, read once (AGI_MODULE_*, AGI_SETTING_*)
  auth.py             KeyAuth: does a request carry "Bearer <key>"?
  mcp.py              McpServer: JSON-RPC 2.0 dispatch (initialize, ping, tools/list, tools/call)
  server.py           HTTP transport: /health, /mcp and the page's routes (HttpApp decides
                      the answer, Handler only moves bytes: testable without a socket)
  clock.py            Clock (now) and SystemClock
  notes.py            NoteStore (append, list) and FileNoteStore (notes.txt)
  agi.py              AgiClient (event, notify) and HttpAgiClient: talks to the AGI
  tools/
    base.py           Tool (the abstraction every tool implements) and ToolRegistry
    get_time.py       get_time: the date and time, with the greeting
    save_note.py      save_note: keeps a note, sends the note_saved event
    list_notes.py     list_notes: the notes so far
  ui/
    page.py           render_page: the page's HTML (filled with str.replace, not format():
                      the CSS has braces and %)
    routes.py         NotesPage: GET /ui/ shows it, POST /ui/note saves a note
tests/                unit tests (unittest), with fakes in fakes.py
```

## Add a tool

1. Make a file in `app/tools/` with a class that extends `Tool`: fill in
   `name`, `description`, `input_schema`, `read_only`, and write `call()`.
   Take what it needs (a store, the clock, the AGI client) in `__init__`.

   ```python
   from .base import Tool

   class Weather(Tool):
       name = "weather"
       description = "The weather in a city today."
       input_schema = {"type": "object", "properties": {"city": {"type": "string", "description": "the city, like Helsinki"}}, "required": ["city"]}
       read_only = True

       def call(self, args):
           return f"Sunny in {args['city']}."
   ```

2. Register it in `main.py`, in the list given to `ToolRegistry`:
   `Weather(),`.

Nothing else changes. Return text; raise an exception to report a failure
(the agent reads its message). Mark it honestly: `read_only = True` if it
only looks, `False` if it changes something (then the person's autonomy
setting decides, and they may be asked first).

A new setting: add it to `module.json` `settings` and read
`AGI_SETTING_<KEY>` (key in capitals) in `app/config.py`. A new event: declare it in
`module.json` `events` and send it with `agi.event(...)`.

## Run the tests

```
python -m unittest
```

They use fakes for the clock, the notes and the AGI: no AGI is called.

## Check it as the AGI does

```
agi module check -setup .
```

It starts the module like the AGI, opens its page and tries its tools.

## The contract, in brief

The AGI starts `run` from `module.json` with:

| Variable | What |
|---|---|
| `AGI_MODULE_ID` | its id (the code reads it, never hard-codes it) |
| `AGI_MODULE_PORT` | the port to listen on, on 127.0.0.1 |
| `AGI_MODULE_KEY` | the key every caller sends: `Authorization: Bearer <key>` |
| `AGI_MODULE_DATA` | its own data folder |
| `AGI_MODULE_DIR` | its code folder |
| `AGI_URL` | the AGI's address |
| `AGI_SETTING_<KEY>` | each setting |

and expects:

- `GET /health` (no key) → `{"ok": true, "module": "<id>", "version": "..."}`
- `POST /mcp` with the key (else 401): MCP over JSON-RPC 2.0, batches too.
  A tool's failure is a result with `"isError": true`.
- its page (`ui`) with the key: the AGI adds it when it shows the page.

It may call the AGI with its key: `POST <AGI_URL>/api/v1/module/event`
`{"type": "note_saved", "text": ...}` and `POST <AGI_URL>/api/v1/module/notify`
`{"text": ..., "level": "ok"}`. Events must be declared in `module.json`
`events`; automations can start on `agi.<module id with _>.<type>` (here
`agi.hello_python.note_saved`). `HttpAgiClient` sends in the background, so it
never holds up a tool; if the AGI is busy or gone it says so in the log and
goes on, and run alone (no `AGI_URL` or key) it sends nothing.

Its tools reach the agent as `hello-python__<tool>`. Everything else:
[SINNON.NET AGI module docs](https://github.com/VitaliKirpuChroma).

## License

MIT, see `LICENSE`.

## Requests and help

- A module you wish your AGI had, or something this one should do:
  [request it](https://www.sinnon.net/support).
- Something does not work: [tell us](https://www.sinnon.net/support),
  with what `agi module check` says.
- SINNON.NET AGI itself: [sinnon.net](https://www.sinnon.net).
