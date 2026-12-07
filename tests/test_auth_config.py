import pathlib
import unittest

from app.auth import KeyAuth
from app.config import VERSION, Config


class KeyAuthTest(unittest.TestCase):
    def test_right_key(self):
        self.assertTrue(KeyAuth("k1").allows("Bearer k1"))

    def test_wrong_or_missing_key(self):
        auth = KeyAuth("k1")
        for got in ["", "Bearer k2", "k1", "Bearer k1 ", "Bearer ключ"]:
            self.assertFalse(auth.allows(got), got)

    def test_no_key_set_allows_nothing(self):
        self.assertFalse(KeyAuth("").allows("Bearer "))


class ConfigTest(unittest.TestCase):
    def test_from_env(self):
        cfg = Config.from_env({
            "AGI_MODULE_ID": "my-id", "AGI_MODULE_PORT": "47555", "AGI_MODULE_KEY": "k",
            "AGI_MODULE_DATA": "d", "AGI_URL": "http://127.0.0.1:1", "AGI_SETTING_GREETING": "Hey",
        })
        self.assertEqual(cfg, Config("my-id", 47555, "k", pathlib.Path("d"), "http://127.0.0.1:1", "Hey", VERSION))

    def test_defaults(self):
        cfg = Config.from_env({})
        self.assertEqual((cfg.port, cfg.key, cfg.agi_url, cfg.greeting), (47400, "", "", "Hello"))


if __name__ == "__main__":
    unittest.main()
