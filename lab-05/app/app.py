import contextvars
import hashlib
import json
import logging
import os
import socket
import sys
import time
import uuid
from pathlib import Path

from flask import Flask, Response, g, jsonify, request
from prometheus_client import (
    CONTENT_TYPE_LATEST,
    Counter,
    Histogram,
    generate_latest,
)
from werkzeug.exceptions import HTTPException

app = Flask(__name__)


request_id_context = contextvars.ContextVar("request_id", default=None)


class JsonFormatter(logging.Formatter):
    def format(self, record):
        entry = {
            "timestamp": self.formatTime(record),
            "level": record.levelname.lower(),
            "message": record.getMessage(),
            "request_id": request_id_context.get(),
        }

        if record.exc_info:
            entry["exception"] = self.formatException(record.exc_info)

        return json.dumps(entry)


handler = logging.StreamHandler(sys.stdout)
handler.setFormatter(JsonFormatter())

root_logger = logging.getLogger()
root_logger.handlers.clear()
root_logger.addHandler(handler)
root_logger.setLevel(logging.INFO)

logger = logging.getLogger("catshop")


# Prometheus
REQUESTS = Counter(
    "app_requests_total",
    "Total number of HTTP requests",
    ["method", "route", "status"],
)

ERRORS = Counter(
    "app_errors_total",
    "Total number of server errors",
    ["method", "route", "status"],
)

REQUEST_DURATION = Histogram(
    "app_request_seconds",
    "HTTP request duration in seconds",
    ["method", "route"],
    buckets=(0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0),
)


APP_ENV = os.environ.get("APP_ENV", "local")

# Three ordinary settings. These are the kind of thing an environment VARIABLE
# holds: not secret, and different per environment on purpose.
LOG_LEVEL = os.environ.get("LOG_LEVEL", "info")
CAT_GREETING = os.environ.get("CAT_GREETING", "meow")
CATS_PER_PAGE = int(os.environ.get("CATS_PER_PAGE", "3"))

# Two credentials. These are the kind of thing an environment SECRET holds, and
# neither is ever printed: what is printed is a fingerprint, which is enough to
# prove two environments hold different values and useless to anyone who reads
# it.
APP_SECRET = os.environ.get("APP_SECRET", "")
DATABASE_URL = os.environ.get("DATABASE_URL", "")

# Baked in at build time (--build-arg), not set at run time. A version that can
# be changed without rebuilding is not telling you which code is running.
GIT_SHA = os.environ.get("GIT_SHA", "unknown")
# Set by the deployment, because the image cannot know its own digest: the
# digest is of the image, so it exists only after the build finished.
IMAGE_DIGEST = os.environ.get("IMAGE_DIGEST", "unknown")

DB_RETRIES = int(os.environ.get("DB_RETRIES", "30"))
COUNTER_FILE = Path(os.environ.get("COUNTER_FILE", "/tmp/visits.txt"))

CATALOGUE = [
    {"sku": "cat-001", "name": "Marsik", "price": 42.0},
    {"sku": "cat-002", "name": "Sirko", "price": 37.5},
    {"sku": "cat-003", "name": "Barsik", "price": 55.0},
    {"sku": "cat-004", "name": "Murchyk", "price": 29.0},
    {"sku": "cat-005", "name": "Lapka", "price": 61.0},
]


def fingerprint(value):
    """A value you can compare and cannot read back.

    sha256 of the value, first twelve hex characters, and an empty value is
    reported as empty rather than as the hash of nothing — otherwise every
    environment that forgot the secret would agree with every other one.
    """
    if not value:
        return "unset"
    return hashlib.sha256(value.encode()).hexdigest()[:12]


def config_hash():
    """What this copy was configured with, as one comparable number.

    The point of this function is the SET it hashes. APP_ENV is not in it, and
    neither is anything the machine decided — the hostname, the port, the
    container id. What is in it is exactly what an environment supplied, with
    secrets entering as fingerprints so this can be served to anybody.

    Two environments with the same hash were configured identically, whatever
    their names say.
    """
    material = {
        "log_level": LOG_LEVEL,
        "cat_greeting": CAT_GREETING,
        "cats_per_page": CATS_PER_PAGE,
        "app_secret": fingerprint(APP_SECRET),
        "database": fingerprint(DATABASE_URL),
    }
    blob = json.dumps(material, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(blob.encode()).hexdigest()[:16]


def metric_route():
    """Use Flask's route template, never a raw URL with unbounded values."""
    if request.url_rule is None:
        return "unmatched"
    return request.url_rule.rule


def metric_method():
    method = request.method
    allowed = {"GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS"}
    return method if method in allowed else "OTHER"


@app.before_request
def start_request():
    request_id = request.headers.get("X-Request-ID", "").strip()

    if not request_id or len(request_id) > 128:
        request_id = uuid.uuid4().hex

    g.request_id = request_id
    g.request_started_at = time.perf_counter()
    g.request_id_token = request_id_context.set(request_id)

    logger.info("request started")


@app.after_request
def finish_request(response):
    route = metric_route()
    method = metric_method()
    status = str(response.status_code)

    elapsed = time.perf_counter() - g.get("request_started_at", time.perf_counter())

    REQUESTS.labels(
        method=method,
        route=route,
        status=status,
    ).inc()

    REQUEST_DURATION.labels(
        method=method,
        route=route,
    ).observe(elapsed)

    # Count server-side failures, not ordinary 404 responses
    if response.status_code >= 500:
        ERRORS.labels(
            method=method,
            route=route,
            status=status,
        ).inc()

    response.headers["X-Request-ID"] = g.get("request_id", "")

    logger.info(
        "request completed",
        extra={"status_code": response.status_code, "duration_seconds": elapsed},
    )

    return response


@app.teardown_request
def clear_request_context(_exception=None):
    token = g.pop("request_id_token", None)
    if token is not None:
        request_id_context.reset(token)


@app.errorhandler(Exception)
def handle_unexpected_error(error):
    if isinstance(error, HTTPException):
        return error

    logger.exception("unhandled application error")
    return jsonify(error="internal server error"), 500


# ── storage ──────────────────────────────────────────────────────────────────
def _db():
    import psycopg

    return psycopg.connect(DATABASE_URL, connect_timeout=3)


def init_db():
    """The database is a separate container and starts at its own pace."""
    for attempt in range(1, DB_RETRIES + 1):
        try:
            with _db() as conn:
                conn.execute(
                    "CREATE TABLE IF NOT EXISTS visits ("
                    "  id serial PRIMARY KEY, at timestamptz DEFAULT now())"
                )
            logger.info("database ready after %s attempt(s)", attempt)
            return True
        except Exception as exc:  # noqa: BLE001
            logger.warning(
                "database not ready (%s/%s): %s",
                attempt,
                DB_RETRIES,
                exc,
            )
            time.sleep(1)

    logger.error("giving up on database; /visits will answer 503")
    return False


def bump_db():
    with _db() as conn:
        conn.execute("INSERT INTO visits DEFAULT VALUES")
        return conn.execute("SELECT count(*) FROM visits").fetchone()[0]


def bump_file():
    COUNTER_FILE.parent.mkdir(parents=True, exist_ok=True)
    n = int(COUNTER_FILE.read_text().strip() or 0) if COUNTER_FILE.exists() else 0
    n += 1
    COUNTER_FILE.write_text(str(n))
    return n


# ── routes ───────────────────────────────────────────────────────────────────
@app.get("/health")
def health():
    """Liveness. Says nothing about the database, on purpose."""
    return "ok\n"


@app.get("/metrics")
def metrics():
    """Prometheus scrape endpoint."""
    return Response(generate_latest(), content_type=CONTENT_TYPE_LATEST)


@app.get("/ready")
def ready():
    """Readiness, and the evidence that this environment is its own environment.

    `config` is the hash; `secret` and `database` are fingerprints. Nothing here
    is a secret, and all of it is comparable between two running copies.
    """
    body = {
        "env": APP_ENV,
        "config": config_hash(),
        "greeting": CAT_GREETING,
        "log_level": LOG_LEVEL,
        "cats_per_page": CATS_PER_PAGE,
        "secret": fingerprint(APP_SECRET),
        "database": fingerprint(DATABASE_URL),
        "store": "postgres" if DATABASE_URL else "file",
    }
    try:
        if DATABASE_URL:
            with _db() as conn:
                conn.execute("SELECT 1")
        return jsonify(ready=True, **body)
    except Exception as exc:  # noqa: BLE001
        return jsonify(ready=False, error=str(exc)[:200], **body), 503


@app.get("/whoami")
def whoami():
    """Which copy answered. With one replica this is noise; with two it is the lesson."""
    return jsonify(
        host=socket.gethostname(),
        env=APP_ENV,
        instance=os.environ.get("INSTANCE_ID", socket.gethostname()),
        forwarded_for=request.headers.get("X-Forwarded-For"),
        request_id=g.request_id,
    )


@app.get("/version")
def version():
    """Which bytes are running. The promotion check reads this."""
    return jsonify(sha=GIT_SHA, digest=IMAGE_DIGEST, env=APP_ENV)


@app.get("/visits")
def visits():
    """This environment's own state, in this environment's own database."""
    try:
        n = bump_db() if DATABASE_URL else bump_file()
        return jsonify(
            visits=n,
            store="postgres" if DATABASE_URL else "file",
            env=APP_ENV,
        )
    except Exception as exc:
        logger.exception("visits operation failed")
        return jsonify(
            error=str(exc)[:200],
            store="postgres" if DATABASE_URL else "file",
        ), 503


@app.get("/cats")
def cats():
    """The shop. Paged by a number the environment chose."""
    page = max(1, int(request.args.get("page", "1")))
    start = (page - 1) * CATS_PER_PAGE
    return jsonify(
        greeting=CAT_GREETING,
        env=APP_ENV,
        page=page,
        per_page=CATS_PER_PAGE,
        total=len(CATALOGUE),
        cats=CATALOGUE[start : start + CATS_PER_PAGE],
    )


@app.get("/fail")
def intentional_failure():
    """A deliberate 500 response for testing error metrics."""
    raise RuntimeError("intentional test error")


if __name__ == "__main__":
    if DATABASE_URL:
        init_db()
    port = int(os.environ.get("PORT", "8080"))

    logger.info(
        "catshop starting on port %s; env=%s; config=%s",
        port,
        APP_ENV,
        config_hash(),
    )

    app.run(host="0.0.0.0", port=port, threaded=True)
