from locust import LoadTestShape

class StressShape(LoadTestShape):
    def tick(self):
        run_time = self.get_run_time()
        if run_time < 30:
            return (100, 10)
        elif run_time < 60:
            return (200, 10)
        elif run_time < 90:
            return (300, 10)
        elif run_time < 120:
            return (400, 10)
        return None
