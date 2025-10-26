"""
locustfile.py - Locust scenario for local load testing

Install Locust with:
    pip install locust

Run with:
    locust -f locustfile.py --host=http://127.0.0.1:5000

Then open http://localhost:8089 in your browser to control the number of users
and the spawn rate. Start small (5-20 users) and increase gradually while
monitoring your test server's CPU, memory and logs.
"""

from locust import HttpUser, task, between


class WebsiteUser(HttpUser):
    wait_time = between(1, 3)

    @task(3)
    def index(self):
        self.client.get("/")

    @task(1)
    def goodbye(self):
        self.client.post("/goodbye", data={"msg": "hello from locust"})
