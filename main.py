"""Hello (Python): an example module for SINNON.NET AGI, standard library only.
This is the composition root: the only place that makes the concrete parts
(in app/) and wires them together from the config."""

from app.agi import HttpAgiClient
from app.auth import KeyAuth
from app.clock import SystemClock
from app.config import Config
from app.mcp import McpServer
from app.notes import FileNoteStore
from app.server import HttpApp, make_server
from app.tools import GetTime, ListNotes, SaveNote, ToolRegistry
from app.ui import NotesPage


def build(cfg: Config) -> HttpApp:
    clock = SystemClock()
    store = FileNoteStore(cfg.data_dir)
    agi = HttpAgiClient(cfg.agi_url, cfg.key)

    save_note = SaveNote(store, clock, agi)
    tools = ToolRegistry([
        GetTime(clock, cfg.greeting),
        save_note,
        ListNotes(store),
    ])

    mcp = McpServer(tools, cfg.module_id, cfg.version)
    page = NotesPage(store, save_note, agi, cfg.greeting)
    return HttpApp(cfg.module_id, cfg.version, mcp, KeyAuth(cfg.key), page)


def main() -> None:
    cfg = Config.from_env()
    server = make_server("127.0.0.1", cfg.port, build(cfg))
    print(f"{cfg.module_id} {cfg.version} listening on 127.0.0.1:{cfg.port}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
