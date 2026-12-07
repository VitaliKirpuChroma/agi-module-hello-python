"""The page's HTML: the notes, newest first, and a form to add one.
Filled in with str.replace (the CSS has braces and %, so no format())."""

import html
from typing import List

PAGE = """<!doctype html><meta charset="utf-8">
<style>body{font:14px system-ui;margin:16px;color:#222}li{margin:2px 0}input{padding:4px 6px;width:55%}</style>
<h3>{greeting}: your notes</h3>
<form method="post" action="note"><input name="text" placeholder="A note" autofocus>
<button>Save</button> <button name="notice" value="1">Save and tell me</button></form>
<ul>{items}</ul>"""


def render_page(greeting: str, notes: List[str]) -> str:
    items = "".join(f"<li>{html.escape(n)}</li>" for n in reversed(notes)) or "<li>No notes yet.</li>"
    return PAGE.replace("{greeting}", html.escape(greeting)).replace("{items}", items)
