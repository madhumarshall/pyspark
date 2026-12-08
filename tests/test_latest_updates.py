from __future__ import annotations

import unittest
from io import StringIO
from pathlib import Path
from unittest.mock import patch
from urllib.error import URLError

from latest_updates import SOURCE_METADATA, check_latest_updates, format_latest_updates
from runManually import main


class LatestUpdatesTests(unittest.TestCase):
    cache = Path(__file__).resolve().parent / "__latest_updates_test_cache__.json"

    def tearDown(self) -> None:
        self.cache.unlink(missing_ok=True)

    def test_online_checks_are_bounded_and_record_checked_at(self) -> None:
        result = check_latest_updates(
            cache_path=self.cache,
            fetcher=lambda source, _timeout: (
                f"Official metadata for {source['title']}",
                source["url"],
            ),
        )
        self.assertEqual("online", result["status"])
        self.assertEqual(min(len(SOURCE_METADATA), 5), len(result["updates"]))
        self.assertTrue(result["checked_at"].endswith("Z"))
        self.assertTrue(self.cache.is_file())
        self.assertIn("Learn next:", format_latest_updates(result))

    def test_network_failure_uses_cache_then_local_metadata(self) -> None:
        check_latest_updates(
            cache_path=self.cache,
            fetcher=lambda source, _timeout: ("Previously verified metadata", source["url"]),
        )

        def fail(_source, _timeout):
            raise URLError("TLS unavailable")

        cached = check_latest_updates(cache_path=self.cache, fetcher=fail)
        self.assertEqual("fallback", cached["status"])
        self.assertTrue(all(item["status"] == "cached" for item in cached["updates"]))
        self.cache.unlink()
        local = check_latest_updates(cache_path=self.cache, fetcher=fail)
        self.assertTrue(all(item["status"] == "local" for item in local["updates"]))

    def test_terminal_latest_command_uses_update_module(self) -> None:
        sample = check_latest_updates(cache_path=self.cache, offline=True)
        with patch("runManually.check_latest_updates", return_value=sample):
            with patch("sys.stdout", new_callable=StringIO) as output:
                self.assertEqual(0, main(["--latest"]))
        self.assertIn("LATEST UPDATES", output.getvalue())


if __name__ == "__main__":
    unittest.main()
