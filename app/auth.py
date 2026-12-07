"""Key auth: allows "Authorization: Bearer <key>"; with no key set, nothing."""

import hmac


class KeyAuth:
    def __init__(self, key: str):
        self._want = ("Bearer " + key).encode() if key else b""

    def allows(self, authorization: str) -> bool:
        got = (authorization or "").encode()
        return bool(self._want) and hmac.compare_digest(got, self._want)
