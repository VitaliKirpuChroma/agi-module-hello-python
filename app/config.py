"""Config: what the module needs from its environment (AGI_MODULE_*, AGI_URL,
AGI_SETTING_<KEY>), read once at start. The README lists every variable."""

import os
import pathlib
from dataclasses import dataclass
from typing import Mapping, Optional

VERSION = "0.2.0"


@dataclass(frozen=True)
class Config:
    module_id: str
    port: int
    key: str
    data_dir: pathlib.Path
    agi_url: str
    greeting: str
    version: str = VERSION

    @classmethod
    def from_env(cls, env: Optional[Mapping[str, str]] = None) -> "Config":
        env = os.environ if env is None else env
        return cls(
            module_id=env.get("AGI_MODULE_ID", ""),
            port=int(env.get("AGI_MODULE_PORT", "47400")),
            key=env.get("AGI_MODULE_KEY", ""),
            data_dir=pathlib.Path(env.get("AGI_MODULE_DATA", "data")),
            agi_url=env.get("AGI_URL", ""),
            greeting=env.get("AGI_SETTING_GREETING", "Hello"),
        )
