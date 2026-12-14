import csv, time
import random
from pathlib import Path

from locust import HttpUser, SequentialTaskSet, task, between, events

USERS_FILE = Path(__file__).parent.parent / "data" / "users.csv"

with open(USERS_FILE) as file:
    USERS = list(csv.DictReader(file))


class Journey(SequentialTaskSet):
    def on_start(self):
        creds = random.choice(USERS)
        response = self.client.post("/login", json=creds)
        self.token = response.json()["token"]

    @task
    def browse(self):
        self.journey_start = time.perf_counter()
        self.client.get("/products")

    @task
    def open_product(self):
        self.product_id = random.randint(1, 20)
        self.client.get(f"/products/{self.product_id}", name="/products/[id]")

    @task
    def add_to_cart(self):

        self.client.post(
            "/cart",
            json={"product_id": self.product_id, "quantity": 1},
            headers={"Authorization": f"Bearer {self.token}"},
        )
        elapsed_ms = (time.perf_counter() - self.journey_start) * 1000
        self.user.environment.events.request.fire(
            request_type="JOURNEY",
            name="browse to cart",
            response_time=elapsed_ms,
            response_length=0,
            exception=None,
            context={},
        )


class JourneyUser(HttpUser):
    host = "http://127.0.0.1:5000"
    wait_time = between(0.5, 1)
    tasks = [Journey]


@events.quitting.add_listener
def check_thresholds(environment, **kwargs):
    # The JOURNEY row includes the wait_time pauses between steps, so it gets
    # a looser limit than a single request. 3000 ms is a placeholder: replace
    # it with a stated requirement.
    for entry in environment.stats.entries.values():
        limit = 3000 if entry.method == "JOURNEY" else 500
        if entry.get_response_time_percentile(0.95) > limit:
            environment.process_exit_code = 1
