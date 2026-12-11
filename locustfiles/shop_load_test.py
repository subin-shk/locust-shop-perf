from locust import HttpUser, task, between, events, LoadTestShape
import random,csv
from pathlib import Path

USERS_FILE = Path(__file__).parent.parent / "data" / "users.csv"

with open(USERS_FILE) as file:
    USERS = list(csv.DictReader(file))
 
class ShopUser(HttpUser):
    host = "http://127.0.0.1:5000"
    wait_time = between(0.5,1)


    def on_start(self):
        creds = random.choice(USERS)
        response = self.client.post("/login", json=creds)
        self.token = response.json()["token"]

    @task(1)
    def view_product_list(self):
        self.client.get("/products")

    @task(3)
    def view_single_product(self):
        product_id = random.randint(1, 20)
        with self.client.get(f"/products/{product_id}", catch_response=True, name="/products/[id]") as response:
            if response.status_code != 200:
                response.failure("Expected Status code 200")
            elif response.json()["id"] != product_id:
                response.failure("Incorrect product returned")

    @task(1)
    def add_to_cart(self):
        product_id = random.randint(1, 20)
        quantity_no = random.randint(1, 10)
        with self.client.post("/cart", json={"product_id":product_id, "quantity":quantity_no}, headers={"Authorization": f"Bearer {self.token}"},catch_response=True) as response:
            if response.status_code != 201:
                response.failure("Expected status code 201")


# class SpikeShape(LoadTestShape):
#     def tick(self):
#         run_time = self.get_run_time()
#         if run_time < 30:
#             return (5, 5)
#         elif run_time < 60:
#             return (50, 50)
#         elif run_time < 90:
#             return (5, 5)
#         return None


# class StressShape(LoadTestShape):
#     def tick(self):
#         run_time = self.get_run_time()
#         if run_time < 30:
#             return (100, 10)
#         elif run_time < 60:
#             return (200, 10)
#         elif run_time < 90:
#             return (300, 10)
#         elif run_time < 120:
#             return (400, 10)
#         return None



@events.quitting.add_listener
def check_thresholds(environment, **kwargs):
    stats = environment.stats.total
    if stats.get_response_time_percentile(0.95) > 500:
        environment.process_exit_code = 1
    if environment.runner.cpu_warning_emitted:
        print("WARNING: Locust CPU was overloaded - results may be unreliable!")
    