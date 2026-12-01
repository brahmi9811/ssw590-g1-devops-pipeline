"""A minimal JSON HTTP API (WSGI, standard library only) around a task board."""
import json
import os
from wsgiref.simple_server import make_server

from .board import TaskBoard
from .models import Member, Priority, Status, TransitionError


def parse_priority(value):
    try:
        return Priority[str(value).upper()]
    except KeyError:
        raise ValueError(f"unknown priority {value!r}; use low, normal or high") from None


def create_app(board=None, version=None):
    board = board if board is not None else TaskBoard()
    version = version or os.environ.get("APP_VERSION", "development")

    def respond(start_response, status, body):
        payload = json.dumps(body).encode("utf-8")
        start_response(status, [("Content-Type", "application/json"), ("Content-Length", str(len(payload)))])
        return [payload]

    def read_json(environ):
        length = int(environ.get("CONTENT_LENGTH") or 0)
        raw = environ["wsgi.input"].read(length) if length else b"{}"
        return json.loads(raw or b"{}")

    def app(environ, start_response):
        method, path = environ["REQUEST_METHOD"], environ.get("PATH_INFO", "/")
        try:
            if method == "GET" and path == "/health":
                return respond(start_response, "200 OK", {"status": "ok", "version": version})
            if method == "GET" and path == "/tasks":
                return respond(start_response, "200 OK", {"tasks": [t.to_dict() for t in board.tasks()], "summary": board.summary()})
            if method == "POST" and path == "/tasks":
                body = read_json(environ)
                task = board.add_task(body.get("title", ""), parse_priority(body.get("priority", "normal")))
                return respond(start_response, "201 Created", task.to_dict())
            if method == "POST" and path.startswith("/tasks/") and path.endswith("/assign"):
                body = read_json(environ)
                task = board.assign(int(path.split("/")[2]), Member(body.get("name", ""), body.get("email", "")))
                return respond(start_response, "200 OK", task.to_dict())
            if method == "POST" and path.startswith("/tasks/") and path.endswith("/move"):
                body = read_json(environ)
                task = board.move(int(path.split("/")[2]), Status(body.get("status")))
                return respond(start_response, "200 OK", task.to_dict())
            return respond(start_response, "404 Not Found", {"error": "not found"})
        except KeyError as error:
            return respond(start_response, "404 Not Found", {"error": str(error).strip("'\"")})
        except (ValueError, TransitionError, json.JSONDecodeError) as error:
            return respond(start_response, "400 Bad Request", {"error": str(error)})

    return app


def main():  # pragma: no cover - exercised by the container, not by unit tests
    port = int(os.environ.get("PORT", "8000"))
    with make_server("0.0.0.0", port, create_app()) as server:
        print(f"TwinTrack {os.environ.get('APP_VERSION', 'development')} listening on {port}", flush=True)
        server.serve_forever()


if __name__ == "__main__":  # pragma: no cover
    main()
