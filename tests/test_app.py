import unittest
from copy import deepcopy
from unittest.mock import patch

from fastapi.testclient import TestClient

from src.app import activities, app


class UnregisterTests(unittest.TestCase):
    def setUp(self):
        state = patch.dict(activities, deepcopy(activities), clear=True)
        state.start()
        self.addCleanup(state.stop)
        self.client = TestClient(app)
        self.addCleanup(self.client.close)

    def test_unregister_removes_only_selected_participant(self):
        before = deepcopy(activities)
        email = before["Chess Club"]["participants"][0]

        response = self.client.delete(
            "/activities/Chess%20Club/unregister", params={"email": email})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(), {"message": f"Unregistered {email} from Chess Club"})
        before["Chess Club"]["participants"].remove(email)
        self.assertEqual(self.client.get("/activities").json(), before)

    def test_unregister_unknown_activity_does_not_change_data(self):
        before = deepcopy(activities)

        response = self.client.delete(
            "/activities/Unknown/unregister",
            params={"email": "michael@mergington.edu"})

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json(), {"detail": "Activity not found"})
        self.assertEqual(activities, before)

    def test_unregister_missing_participant_does_not_change_data(self):
        before = deepcopy(activities)

        response = self.client.delete(
            "/activities/Chess%20Club/unregister",
            params={"email": "missing@mergington.edu"})

        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            response.json(),
            {"detail": "Student is not signed up for this activity"})
        self.assertEqual(activities, before)

    def test_signup_unregister_and_sign_up_again(self):
        params = {"email": "student+chess@mergington.edu"}
        signup_url = "/activities/Chess%20Club/signup"
        unregister_url = "/activities/Chess%20Club/unregister"

        self.assertEqual(
            self.client.post(signup_url, params=params).status_code, 200)
        self.assertEqual(
            self.client.delete(unregister_url, params=params).status_code, 200)
        self.assertEqual(
            self.client.post(signup_url, params=params).status_code, 200)
