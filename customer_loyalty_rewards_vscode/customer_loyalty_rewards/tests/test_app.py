import os
import tempfile
import unittest

import app as loyalty


class LoyaltyAppTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.NamedTemporaryFile(delete=False)
        self.tmp.close()
        loyalty.DATABASE = self.tmp.name
        loyalty.app.config["TESTING"] = True
        loyalty.app.config["WTF_CSRF_ENABLED"] = False
        loyalty.init_db()
        self.client = loyalty.app.test_client()

    def tearDown(self):
        os.unlink(self.tmp.name)

    def register_and_login(self):
        self.client.post("/register", data={
            "name": "Test Customer", "email": "test@example.com", "password": "password123"
        }, follow_redirects=True)
        return self.client.post("/login", data={
            "email": "test@example.com", "password": "password123"
        }, follow_redirects=True)

    def test_customer_registration_and_login(self):
        response = self.register_and_login()
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Welcome back, Test", response.data)

    def test_valid_code_awards_points(self):
        self.register_and_login()
        response = self.client.post("/redeem", data={"code": "BOX-LOYAL-1001"}, follow_redirects=True)
        self.assertIn(b"10 points have been added", response.data)
        with loyalty.get_db() as db:
            customer = db.execute("SELECT points FROM customers WHERE email='test@example.com'").fetchone()
        self.assertEqual(customer["points"], 10)

    def test_same_code_cannot_be_reused(self):
        self.register_and_login()
        self.client.post("/redeem", data={"code": "BOX-LOYAL-1001"}, follow_redirects=True)
        response = self.client.post("/redeem", data={"code": "BOX-LOYAL-1001"}, follow_redirects=True)
        self.assertIn(b"already been used", response.data)
        with loyalty.get_db() as db:
            customer = db.execute("SELECT points FROM customers WHERE email='test@example.com'").fetchone()
        self.assertEqual(customer["points"], 10)

    def test_unknown_code_is_rejected(self):
        self.register_and_login()
        response = self.client.post("/redeem", data={"code": "NOT-A-REAL-CODE"}, follow_redirects=True)
        self.assertIn(b"find that code", response.data)

    def test_demo_codes_are_seeded_when_custom_codes_exist(self):
        demo_hash = loyalty.hash_code("BOX-LOYAL-1001")
        with loyalty.get_db() as db:
            db.execute("DELETE FROM reward_codes")
            db.execute(
                "INSERT INTO reward_codes(code_hash, points, created_at) VALUES (?, ?, ?)",
                (loyalty.hash_code("BOX-CUSTOM-0001"), 25, loyalty.now())
            )

        loyalty.init_db()

        with loyalty.get_db() as db:
            demo_code = db.execute(
                "SELECT points, status FROM reward_codes WHERE code_hash = ?",
                (demo_hash,)
            ).fetchone()
        self.assertIsNotNone(demo_code)
        self.assertEqual(demo_code["points"], loyalty.POINTS_PER_CODE)
        self.assertEqual(demo_code["status"], "unused")

    def test_admin_login_and_dashboard(self):
        response = self.client.post("/admin/login", data={
            "username": loyalty.ADMIN_USERNAME, "password": loyalty.ADMIN_PASSWORD
        }, follow_redirects=True)
        self.assertIn(b"Rewards overview", response.data)
        codes_response = self.client.get("/admin/codes")
        self.assertEqual(codes_response.status_code, 200)
        self.assertIn(b"Generate secure codes", codes_response.data)


if __name__ == "__main__":
    unittest.main()
