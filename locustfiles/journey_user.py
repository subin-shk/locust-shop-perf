import csv
import random
from pathlib import Path

from locust import HttpUser, SequentialTaskSet, task, between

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
        self.client.get("/products")

    @task
    def open_product(self):
        self.client.get("/products/5", name="/products/[id]")

    @task
    def add_to_cart(self):
        self.client.post(
            "/cart",
            json={"product_id": 5, "quantity": 1},
            headers={"Authorization": f"Bearer {self.token}"},
        )


class JourneyUser(HttpUser):
    host = "http://127.0.0.1:5000"
    wait_time = between(0.5, 1)
    tasks = [Journey]
