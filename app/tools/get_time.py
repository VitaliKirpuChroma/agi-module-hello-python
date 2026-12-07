"""Tool get_time: the date and time, with the person's greeting."""

from ..clock import Clock
from .base import Tool


class GetTime(Tool):
    name = "get_time"
    description = "The date and time on this PC, and the time zone."
    input_schema = {"type": "object", "properties": {}}
    read_only = True

    def __init__(self, clock: Clock, greeting: str):
        self._clock = clock
        self._greeting = greeting

    def call(self, args: dict) -> str:
        now = self._clock.now()
        return f"{self._greeting}! It is {now:%A %d %B %Y, %H:%M} ({now.tzname()})"
