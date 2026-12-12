import unittest

import config


class ConfigTests(unittest.TestCase):
    def test_missing_api_key_is_reported(self):
        original = config.OPENAI_API_KEY
        try:
            config.OPENAI_API_KEY = ""
            error = config.validate_openai_config()
            self.assertIn("OPENAI_API_KEY", error)
        finally:
            config.OPENAI_API_KEY = original


if __name__ == "__main__":
    unittest.main()
