from locust import LoadTestShape


class SpikeShape(LoadTestShape):
    def tick(self):
        run_time = self.get_run_time()
        if run_time < 30:
            return (5, 5)
        elif run_time < 60:
            return (50, 50)
        elif run_time < 90:
            return (5, 5)
        return None
