from locust import LoadTestShape


class LoadShape(LoadTestShape):
    def tick(self):
        run_time = self.get_run_time()
        if run_time < 60:
            return (20, 5)
        return None
