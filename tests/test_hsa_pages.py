"""The HSA Receipts web app is served at /hsa/ and at the root of hsa.peaccion.com."""
import unittest

from fastapi import FastAPI
from fastapi.testclient import TestClient

import hsa_pages


class HsaPagesTests(unittest.TestCase):
    def setUp(self):
        app = FastAPI()

        @app.get("/")
        def math_home():
            return {"page": "math"}

        hsa_pages.register(app)
        self.client = TestClient(app)

    def test_app_at_hsa_path(self):
        self.assertEqual(self.client.get("/hsa", follow_redirects=False).headers["location"], "/hsa/")
        page = self.client.get("/hsa/")
        self.assertEqual(page.status_code, 200)
        self.assertIn("<title>HSA Receipts</title>", page.text)
        self.assertEqual(page.headers["cache-control"], "no-cache")
        self.assertEqual(self.client.get("/hsa/js/app.js").status_code, 200)

    def test_subdomain_serves_app_at_root(self):
        sub = {"host": "hsa.peaccion.com"}
        self.assertIn("<title>HSA Receipts</title>", self.client.get("/", headers=sub).text)
        self.assertEqual(self.client.get("/sw.js", headers=sub).status_code, 200)
        self.assertIn("Privacy Policy", self.client.get("/privacy", headers=sub).text)
        self.assertEqual(self.client.get("/hsa-receipts", headers=sub).status_code, 200)

    def test_main_site_unchanged(self):
        self.assertEqual(self.client.get("/").json(), {"page": "math"})
        self.assertEqual(self.client.get("/", headers={"host": "www.peaccion.com"}).json(), {"page": "math"})
        self.assertNotIn("cache-control", self.client.get("/").headers)


if __name__ == "__main__":
    unittest.main()
