import os
import unittest
from unittest.mock import patch
from app import cloud_config

class CloudConfigTests(unittest.TestCase):
    def test_disabled_by_default(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertEqual(cloud_config(), {"enabled": False})
    def test_secret_never_exposed(self):
        with patch.dict(os.environ, {"HEALTHCAR_CLOUD_ENABLED":"true","HEALTHCAR_SUPABASE_URL":"https://abcdefghijklmnopqrst.supabase.co","HEALTHCAR_SUPABASE_PUBLISHABLE_KEY":"sb_secret_example12345"},clear=True):
            self.assertEqual(cloud_config(), {"enabled": False})
    def test_only_valid_explicit_configuration(self):
        with patch.dict(os.environ, {"HEALTHCAR_CLOUD_ENABLED":"true","HEALTHCAR_SUPABASE_URL":"https://abcdefghijklmnopqrst.supabase.co","HEALTHCAR_SUPABASE_PUBLISHABLE_KEY":"sb_publishable_example12345"},clear=True):
            self.assertTrue(cloud_config()["enabled"])
