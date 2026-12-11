"""Synthetic preflight tests; no original models or archives are used."""
import hashlib
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import check_model_archives as preflight


class ArchivePreflightTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.expected = {k: hashlib.sha256(k.encode()).hexdigest()
                         for k in ('thermal', 'charging')}

    def write_pair(self):
        for k in self.expected:
            (self.root / (k + '.zip')).write_bytes(k.encode())

    def check(self):
        result = preflight.inspect(self.root, self.expected)
        self.assertFalse(result['model_export_verified'])
        self.assertFalse(result['deployment_verified'])
        return result

    def test_missing(self):
        self.assertFalse(self.check()['archive_identity_verified'])

    def test_exact_match(self):
        self.write_pair()
        self.assertTrue(self.check()['archive_identity_verified'])

    def test_duplicate(self):
        self.write_pair()
        (self.root / 'copy.zip').write_bytes(b'thermal')
        self.assertFalse(self.check()['archive_identity_verified'])

    def test_corrupted(self):
        self.write_pair()
        (self.root / 'thermal.zip').write_bytes(b'changed')
        self.assertFalse(self.check()['archive_identity_verified'])

    def test_symlink_ignored(self):
        self.write_pair()
        try:
            (self.root / 'link.zip').symlink_to(self.root / 'thermal.zip')
        except OSError:
            self.skipTest('Symlink creation unavailable')
        self.assertTrue(self.check()['archive_identity_verified'])

    def test_read_error(self):
        self.write_pair()
        with patch.object(preflight, 'digest', side_effect=OSError):
            result = self.check()
        self.assertFalse(result['archive_identity_verified'])
        self.assertEqual(len(result['read_errors']), 2)

    def test_missing_directory(self):
        with self.assertRaises(ValueError):
            preflight.inspect(self.root / 'missing', self.expected)


if __name__ == '__main__':
    unittest.main()
