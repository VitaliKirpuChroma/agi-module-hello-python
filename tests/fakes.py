"""Fakes for the tests: a fixed clock, notes in memory, an AGI that only
remembers what it was told (no real AGI is ever called)."""

import datetime


class FixedClock:
    def __init__(self, when=None):
        tz = datetime.timezone(datetime.timedelta(hours=2), "EET")
        self.when = when or datetime.datetime(2026, 12, 7, 9, 5, tzinfo=tz)

    def now(self):
        return self.when


class MemoryNoteStore:
    def __init__(self, notes=None):
        self.notes = list(notes or [])

    def append(self, when, text):
        self.notes.append(f"{when:%Y-%m-%d %H:%M} {text}")

    def list(self):
        return list(self.notes)


class FakeAgi:
    def __init__(self):
        self.events = []
        self.notices = []

    def event(self, type_, text):
        self.events.append((type_, text))

    def notify(self, text, level="info"):
        self.notices.append((text, level))
