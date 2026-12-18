"""Completion API tests using real persistence in temporary storage."""

import json
from pathlib import Path
import socket
import tempfile
import threading
import time
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import uvicorn

from app.main import app


class CompletionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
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
        directory = tempfile.TemporaryDirectory(prefix="codexlab-completion-")
        self.addCleanup(directory.cleanup)
        self.data_file = Path(directory.name) / "tasks.json"
        self.tasks = [
            {
                "id": task_id, "title": f"Task {task_id}",
                "description": "Fixture", "priority": "medium",
                "status": "open", "created_at": "2026-01-01T00:00:00Z",
                "completed_at": None,
            }
            for task_id in [1, 2]
        ]
        self.data_file.write_text(json.dumps(self.tasks), encoding="utf-8")
        storage = patch("app.store.DATA_FILE", self.data_file)
        storage.start()
        self.addCleanup(storage.stop)

    def request(self, method, path):
        request = Request(self.base_url + path, method=method)
        with urlopen(request, timeout=5) as response:
            self.assertEqual(response.status, 200)
            return json.load(response)

    def test_completion_persists_across_get_and_disk_read(self):
        completed = self.request("POST", "/tasks/1/complete")
        self.assertEqual(completed["status"], "done")
        self.assertIsNotNone(completed["completed_at"])
        fetched = self.request("GET", "/tasks/1")
        self.assertEqual(fetched, completed)
        stored = json.loads(self.data_file.read_text(encoding="utf-8"))
        self.assertEqual(stored[0]["status"], "done")
        self.assertIsNotNone(stored[0]["completed_at"])
        self.assertEqual(stored[1], self.tasks[1])
        self.assertEqual(self.request("GET", "/tasks?status=done"), [completed])
        self.assertEqual(
            [task["id"] for task in self.request("GET", "/tasks?status=open")], [2]
        )

    def test_missing_task_returns_404_without_changing_storage(self):
        before = self.data_file.read_bytes()
        with self.assertRaises(HTTPError) as raised:
            self.request("POST", "/tasks/999/complete")
        with raised.exception as response:
            self.assertEqual(response.code, 404)
        self.assertEqual(self.data_file.read_bytes(), before)
