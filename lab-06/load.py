import argparse, random, time, urllib.error, urllib.request, uuid

p = argparse.ArgumentParser()
p.add_argument("--fail", type=float, default=0.0, help="share of /fail requests, 0..1")
p.add_argument("--unique-ids", action="store_true", help="new X-Request-ID on every request")
a = p.parse_args()

BASE = "http://localhost:8000"
PATHS = ["/health", "/ready", "/cats", "/cats?page=2", "/whoami", "/visits", "/no-such-page"]

while True:
    path = "/fail" if random.random() < a.fail else random.choice(PATHS)
    headers = {"X-Request-ID": uuid.uuid4().hex} if a.unique_ids else {}
    try:
        urllib.request.urlopen(urllib.request.Request(BASE + path, headers=headers), timeout=5).read()
    except urllib.error.HTTPError:
        pass
    time.sleep(0.05)