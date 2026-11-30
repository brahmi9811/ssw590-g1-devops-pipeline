import io
import json
import unittest

from twintrack import create_app


def call(app, method, path, body=None):
    raw = json.dumps(body).encode() if body is not None else b""
    environ = {"REQUEST_METHOD": method, "PATH_INFO": path, "CONTENT_LENGTH": str(len(raw)), "wsgi.input": io.BytesIO(raw)}
    captured = {}

    def start_response(status, headers):
        captured["status"] = int(status.split()[0])

    payload = b"".join(app(environ, start_response))
    return captured["status"], json.loads(payload)


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.app = create_app(version="1.0.7")

    def test_health_reports_the_version(self):
        self.assertEqual(call(self.app, "GET", "/health"), (200, {"status": "ok", "version": "1.0.7"}))

    def test_create_assign_and_move_a_task(self):
        status, task = call(self.app, "POST", "/tasks", {"title": "Demo task", "priority": "high"})
        self.assertEqual((status, task["id"], task["priority"]), (201, 1, "high"))
        status, _ = call(self.app, "POST", "/tasks/1/assign", {"name": "Casey Example", "email": "casey@example.com"})
        self.assertEqual(status, 200)
        status, task = call(self.app, "POST", "/tasks/1/move", {"status": "in_progress"})
        self.assertEqual((status, task["status"]), (200, "in_progress"))
        _, listing = call(self.app, "GET", "/tasks")
        self.assertEqual(listing["summary"], {"todo": 0, "in_progress": 1, "done": 0})

    def test_bad_input_gives_400_and_unknown_task_404(self):
        self.assertEqual(call(self.app, "POST", "/tasks", {"title": "x", "priority": "urgent"})[0], 400)
        self.assertEqual(call(self.app, "POST", "/tasks/1/move", {"status": "done"})[0], 404)
        call(self.app, "POST", "/tasks", {"title": "Needs an owner"})
        self.assertEqual(call(self.app, "POST", "/tasks/1/move", {"status": "in_progress"})[0], 400)

    def test_unknown_route_is_404(self):
        self.assertEqual(call(self.app, "GET", "/nope")[0], 404)


if __name__ == "__main__":
    unittest.main()
