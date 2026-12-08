import json
import threading
import unittest
from dataclasses import asdict
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from pyspark_catalog import GROUPS
from runManuallyUi import build_catalog, create_server


class ManualUiTests(unittest.TestCase):
    def test_catalog_payload_covers_every_group_topic_and_field(self) -> None:
        payload = build_catalog()["groups"]
        self.assertEqual(
            [group.group_id for group in GROUPS],
            [group["group_id"] for group in payload],
        )
        for source, rendered in zip(GROUPS, payload, strict=True):
            self.assertEqual(source.title, rendered["title"])
            self.assertEqual(source.summary, rendered["summary"])
            self.assertEqual(
                [asdict(topic) for topic in source.topics],
                rendered["topics"],
            )

    def test_local_http_endpoints_and_quit(self) -> None:
        server = create_server(port=0)
        thread = threading.Thread(target=server.serve_forever)
        thread.start()
        base = f"http://127.0.0.1:{server.server_port}"
        try:
            with urlopen(base + "/") as response:
                body = response.read().decode("utf-8")
                self.assertEqual(200, response.status)
                self.assertIn("Display only", body)
                self.assertIn("Copy snippet", body)
                self.assertIn("Latest Updates", body)
                self.assertIn("/api/latest", body)
            with urlopen(base + "/api/catalog") as response:
                payload = json.load(response)
                self.assertEqual(
                    sum(len(group.topics) for group in GROUPS),
                    sum(len(group["topics"]) for group in payload["groups"]),
                )
            with self.assertRaises(HTTPError) as missing:
                urlopen(base + "/missing")
            self.assertEqual(404, missing.exception.code)
            missing.exception.close()
            with urlopen(Request(base + "/quit", method="POST")) as response:
                self.assertEqual({"status": "stopping"}, json.load(response))
        finally:
            thread.join(timeout=5)
            if thread.is_alive():
                server.shutdown()
                thread.join(timeout=5)
            server.server_close()
        self.assertFalse(thread.is_alive())


if __name__ == "__main__":
    unittest.main()
