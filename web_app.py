import argparse
import json
import random
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

import json_parser


ROOT = Path(__file__).resolve().parent
STATIC_ROOT = ROOT / "web"


def database_records() -> list[dict[str, Any]]:
    return json_parser.load_database()["records"]


def category_counts() -> dict[str, int]:
    counts: dict[str, int] = {}
    for record in database_records():
        category = record["category"]
        counts[category] = counts.get(category, 0) + 1
    return dict(sorted(counts.items()))


def normalize_categories(categories: list[str]) -> set[str]:
    normalized: set[str] = set()
    for category in categories:
        value = category.strip().lower()
        if not value:
            continue
        normalized.add(json_parser.CATEGORY_ALIASES.get(value, value))
    return normalized


def records_for_categories(categories: list[str]) -> list[dict[str, Any]]:
    selected = normalize_categories(categories)
    if not selected:
        return database_records()
    return [record for record in database_records() if record["category"] in selected]


def choose_record(categories: list[str], topic_id: str | None = None) -> dict[str, Any]:
    records = records_for_categories(categories)
    if topic_id:
        for record in records:
            if record["id"] == topic_id:
                return record
        raise ValueError("Selected topic was not found in the chosen categories.")

    if not records:
        raise ValueError("No topics found for the selected categories.")

    weights = [max(1, record.get("frequency") or 1) for record in records]
    return random.choices(records, weights=weights, k=1)[0]


def summarize_topic(record: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": record["id"],
        "category": record["category"],
        "title": record["title"],
        "type": record.get("type"),
        "creator": record.get("creator"),
        "date": record.get("date"),
        "frequency": record.get("frequency"),
    }


class QuizbowlHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/":
            self.serve_file(STATIC_ROOT / "index.html", "text/html; charset=utf-8")
            return
        if parsed.path == "/api/meta":
            self.write_json({"categories": category_counts()})
            return
        if parsed.path == "/api/topics":
            query = parse_qs(parsed.query)
            categories = query.get("category", []) + ",".join(query.get("categories", [])).split(",")
            limit = int(query.get("limit", ["50"])[0])
            records = records_for_categories(categories)
            self.write_json({"topics": [summarize_topic(record) for record in records[:limit]]})
            return
        if parsed.path.startswith("/static/"):
            filename = parsed.path.removeprefix("/static/")
            self.serve_static(filename)
            return
        self.write_error(HTTPStatus.NOT_FOUND, "Route not found.")

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path != "/api/generate":
            self.write_error(HTTPStatus.NOT_FOUND, "Route not found.")
            return

        try:
            payload = self.read_json()
            categories = payload.get("categories") or []
            if not isinstance(categories, list):
                raise ValueError("categories must be a list.")
            topic_id = payload.get("topicId")
            record = choose_record(categories, topic_id)
            question = json_parser.chatfunc(record=record)
            self.write_json({"topic": summarize_topic(record), "question": question})
        except Exception as exc:
            self.write_error(HTTPStatus.BAD_REQUEST, str(exc))

    def serve_static(self, filename: str) -> None:
        safe_path = (STATIC_ROOT / filename).resolve()
        if STATIC_ROOT.resolve() not in safe_path.parents:
            self.write_error(HTTPStatus.FORBIDDEN, "Invalid static path.")
            return

        content_types = {
            ".css": "text/css; charset=utf-8",
            ".js": "text/javascript; charset=utf-8",
            ".html": "text/html; charset=utf-8",
        }
        self.serve_file(safe_path, content_types.get(safe_path.suffix, "application/octet-stream"))

    def serve_file(self, path: Path, content_type: str) -> None:
        if not path.exists() or not path.is_file():
            self.write_error(HTTPStatus.NOT_FOUND, "File not found.")
            return
        data = path.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def read_json(self) -> dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0"))
        if length == 0:
            return {}
        raw = self.rfile.read(length).decode("utf-8")
        data = json.loads(raw)
        if not isinstance(data, dict):
            raise ValueError("Expected a JSON object.")
        return data

    def write_json(self, payload: dict[str, Any], status: HTTPStatus = HTTPStatus.OK) -> None:
        data = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def write_error(self, status: HTTPStatus, message: str) -> None:
        self.write_json({"error": message}, status)

    def log_message(self, format: str, *args: Any) -> None:
        print(f"{self.address_string()} - {format % args}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the local quizbowl generator web app.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()

    server = ThreadingHTTPServer((args.host, args.port), QuizbowlHandler)
    print(f"Serving quizbowl generator at http://{args.host}:{args.port}")
    server.serve_forever()


if __name__ == "__main__":
    main()
