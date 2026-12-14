"""
Practice API used as the target of our Locust tests.

It runs only on this computer (127.0.0.1), so we can send as much load
as we like without affecting anyone else's server.
You do not need to understand this file yet - treat it as the
"application under test".
"""
import itertools
import logging
import random
import secrets
import time
from pathlib import Path

from flask import Flask, g, jsonify, request

app = Flask(__name__)

# Server-side evidence: one line per request, with a wall-clock timestamp and how
# long the app itself spent on it. Written to results/app_requests.log (not committed).
LOG_FILE = Path(__file__).parent.parent / "results" / "app_requests.log"
LOG_FILE.parent.mkdir(exist_ok=True)
request_log = logging.getLogger("app_requests")
request_log.setLevel(logging.INFO)
request_log.propagate = False
_handler = logging.FileHandler(LOG_FILE, mode="w")  # fresh file on every app start
_handler.setFormatter(logging.Formatter("%(asctime)s.%(msecs)03d %(message)s", "%H:%M:%S"))
request_log.addHandler(_handler)


@app.before_request
def start_timer():
    g.start = time.perf_counter()


@app.after_request
def log_request(response):
    ms = (time.perf_counter() - g.start) * 1000
    request_log.info("%s %s %s %.0fms", request.method, request.path, response.status_code, ms)
    return response

PRODUCTS = [{"id": i, "name": f"Product {i}", "price": 10 + i} for i in range(1, 21)]
CART_ITEM_IDS = itertools.count(1)  # gives 1, 2, 3 ... one new id per cart item

# Test accounts: user1 ... user5, all with the password "pass123".
USERS = {f"user{i}": "pass123" for i in range(1, 6)}
TOKENS = {}  # token -> username, filled in by /login


@app.post("/login")
def login():
    """Log in with JSON {"username": "user1", "password": "pass123"}. Returns a token."""
    time.sleep(random.uniform(0.1, 0.2))  # pretend to check a password hash (100-200 ms)
    body = request.get_json(silent=True) or {}
    username = body.get("username")
    if USERS.get(username) != body.get("password"):
        return jsonify(error="Wrong username or password"), 401
    token = secrets.token_hex(16)
    TOKENS[token] = username
    return jsonify(token=token)


def logged_in_user():
    """Return the username for the request's 'Authorization: Bearer <token>' header, or None."""
    header = request.headers.get("Authorization", "")
    if not header.startswith("Bearer "):
        return None
    return TOKENS.get(header.removeprefix("Bearer "))


@app.get("/health")
def health():
    return jsonify(status="ok")


@app.get("/products")
def list_products():
    time.sleep(random.uniform(0.05, 0.15))  # pretend to query a database (50-150 ms)
    return jsonify(PRODUCTS)


@app.get("/products/<int:product_id>")
def get_product(product_id):
    time.sleep(random.uniform(0.02, 0.06))
    for product in PRODUCTS:
        if product["id"] == product_id:
            return jsonify(product)
    return jsonify(error="Product not found"), 404


@app.post("/cart")
def add_to_cart():
    """Add a product to the cart. Expects JSON like {"product_id": 3, "quantity": 2}."""
    if logged_in_user() is None:
        return jsonify(error="Log in first"), 401
    time.sleep(random.uniform(0.03, 0.08))  # pretend to write to a database (30-80 ms)
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return jsonify(error="Body must be JSON"), 400

    product_id = body.get("product_id")
    quantity = body.get("quantity")
    if not isinstance(quantity, int) or not 1 <= quantity <= 10:
        return jsonify(error="quantity must be a whole number from 1 to 10"), 400

    for product in PRODUCTS:
        if product["id"] == product_id:
            return jsonify(
                cart_item_id=next(CART_ITEM_IDS),
                product_id=product_id,
                quantity=quantity,
                total=product["price"] * quantity,
            ), 201
    return jsonify(error="Product not found"), 404


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, threaded=True)
