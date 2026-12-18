"""API regression tests: python -m unittest discover -s tests -v."""

import json
import socket
import threading
import time
import unittest
from urllib.error import HTTPError
from urllib.request import urlopen
from unittest.mock import patch

import uvicorn

from app.main import app


class StatusFilterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """Serve the real API on an available local port."""
        listener = socket.socket()
        listener.bind(("127.0.0.1", 0))
        cls.addClassCleanup(listener.close)
        cls.base_url = f"http://127.0.0.1:{listener.getsockname()[1]}"
        cls.server = uvicorn.Server(uvicorn.Config(app, log_level="error"))
        cls.thread = threading.Thread(
            target=cls.server.run, kwargs={"sockets": [listener]}, daemon=True
        )
        cls.thread.start()
        cls.addClassCleanup(cls.stop_server)
        deadline = time.monotonic() + 10
        while not cls.server.started:
            if not cls.thread.is_alive() or time.monotonic() >= deadline:
                raise RuntimeError("Test API failed to start")
            time.sleep(0.01)

    @classmethod
    def stop_server(cls):
        cls.server.should_exit = True
        cls.thread.join(timeout=10)

    def setUp(self):
        self.tasks = [
            {
                "id": task_id,
                "title": f"Task {task_id}",
                "description": "Test fixture",
                "status": status,
                "priority": "medium",
                "created_at": "2026-01-01T00:00:00Z",
                "completed_at": None,
            }
            for task_id, status in [(1, "open"), (2, "done"), (3, "open")]
        ]
        loader = patch("app.service.load_tasks", return_value=self.tasks)
        self.load_tasks = loader.start()
        self.addCleanup(loader.stop)

    def prepare_search_tasks(self):
        self.tasks[0].update(title="Prepare Launch Plan", description="")
        self.tasks[1].update(title="Release recap", description="Review the LAUNCH results")
        self.tasks[2].update(title="Other work", description="Unrelated notes")

    def test_search_matches_title_substring_case_insensitively(self):
        self.prepare_search_tasks()
        tasks = self.get_tasks("?q=pArE")
        self.assertEqual([task["id"] for task in tasks], [1])

    def test_search_matches_description_substring_case_insensitively(self):
        self.prepare_search_tasks()
        tasks = self.get_tasks("?q=SuLt")
        self.assertEqual([task["id"] for task in tasks], [2])

    def test_search_matches_either_field(self):
        self.prepare_search_tasks()
        tasks = self.get_tasks("?q=LaUnCh")
        self.assertEqual([task["id"] for task in tasks], [1, 2])

    def test_search_combines_with_status(self):
        self.prepare_search_tasks()
        for status, expected in [("open", [1]), ("done", [2])]:
            with self.subTest(status=status):
                tasks = self.get_tasks(f"?status={status}&q=launch")
                self.assertEqual([task["id"] for task in tasks], expected)

    def test_search_without_matches_returns_empty_list(self):
        self.prepare_search_tasks()
        self.assertEqual(self.get_tasks("?q=missing"), [])

    def test_search_empty_storage_returns_empty_list(self):
        self.load_tasks.return_value = []
        self.assertEqual(self.get_tasks("?q=launch"), [])

    def test_empty_search_returns_validation_error(self):
        with self.assertRaises(HTTPError) as raised:
            self.get_tasks("?q=")
        with raised.exception as response:
            self.assertEqual(response.code, 422)
            self.assertEqual(json.load(response)["detail"][0]["loc"], ["query", "q"])

    def get_tasks(self, query=""):
        with urlopen(f"{self.base_url}/tasks{query}", timeout=5) as response:
            self.assertEqual(response.status, 200)
            return json.load(response)

    def test_open_returns_only_open_tasks(self):
        tasks = self.get_tasks("?status=open")
        self.assertEqual([task["id"] for task in tasks], [1, 3])
        self.assertTrue(all(task["status"] == "open" for task in tasks))

    def test_done_returns_only_done_tasks(self):
        tasks = self.get_tasks("?status=done")
        self.assertEqual([task["id"] for task in tasks], [2])
        self.assertTrue(all(task["status"] == "done" for task in tasks))

    def test_no_filter_returns_all_tasks(self):
        self.assertEqual([task["id"] for task in self.get_tasks()], [1, 2, 3])

    def test_no_matching_status_returns_empty_list(self):
        self.load_tasks.return_value = [self.tasks[1]]
        self.assertEqual(self.get_tasks("?status=open"), [])

    def test_empty_storage_returns_empty_list(self):
        self.load_tasks.return_value = []
        self.assertEqual(self.get_tasks("?status=done"), [])

    def test_invalid_status_returns_validation_error(self):
        with self.assertRaises(HTTPError) as raised:
            self.get_tasks("?status=invalid")
        with raised.exception as response:
            self.assertEqual(response.code, 422)
            detail = json.load(response)["detail"]
        self.assertEqual(detail[0]["loc"], ["query", "status"])


if __name__ == "__main__":
    unittest.main()
