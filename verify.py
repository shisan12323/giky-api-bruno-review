from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import subprocess
import threading


task_id = "6ff0a8d9-26af-474d-8fe7-17ee5557d77c"
fixture_key = "test-only-not-a-giky-key"
requests_seen = []


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        auth = self.headers.get("Authorization")
        requests_seen.append((self.path, auth == f"Bearer {fixture_key}", auth is None))
        if self.path == "/api/catalog" and auth is None:
            payload = {"currency": "USD", "models": [{"slug": "synthetic-demo"}]}
        elif self.path == f"/v1/tasks/{task_id}" and auth == f"Bearer {fixture_key}":
            payload = {"id": task_id, "status": "succeeded"}
        else:
            self.send_error(400, "Unexpected fixture request")
            return
        data = json.dumps(payload).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):
        pass


with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{server.server_port}"
    args = ["bru", "run", "--env", "giky", "--env-var", f"baseURL={base}",
            "--env-var", f"gikyApiKey={fixture_key}"]
    try:
        correct = subprocess.run([*args, "--env-var", f"taskId={task_id}"], text=True, capture_output=True, timeout=35)
        print(correct.stdout)
        if correct.returncode != 0:
            raise RuntimeError(correct.stderr)
        assert "Catalog has USD model metadata" in correct.stdout
        assert "Status belongs to the requested existing task" in correct.stdout
        assert requests_seen == [("/api/catalog", False, True), (f"/v1/tasks/{task_id}", True, False)]
        rejected = subprocess.run(
            [*args, "--env-var", "taskId=invalid", "02-existing-task.yml"], text=True, capture_output=True, timeout=35,
        )
        assert rejected.returncode != 0 and "UUID" in rejected.stdout + rejected.stderr
        assert len(requests_seen) == 2
    finally:
        server.shutdown()
        thread.join()
print("Bruno native CLI verified two requests, both assertions, credential separation, and invalid-UUID blocking.")
