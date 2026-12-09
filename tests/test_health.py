"""HTTP contract tests for the application health endpoint."""

import unittest

from collegebot import create_app


class HealthTests(unittest.TestCase):
    def setUp(self):
        self.client = create_app().test_client()

    def test_health_returns_json(self):
        response = self.client.get("/health")

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.is_json)
        self.assertEqual(response.get_json(), {"status": "ok"})

    def test_health_rejects_post(self):
        self.assertEqual(self.client.post("/health").status_code, 405)
