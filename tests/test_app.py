from copy import deepcopy
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from src.app import activities, app


@pytest.fixture(autouse=True)
def isolated_activities():
    with patch.dict(activities, deepcopy(activities), clear=True):
        yield


@pytest.fixture
def client(isolated_activities):
    with TestClient(app) as test_client:
        yield test_client


def test_unregister_removes_only_selected_participant(client):
    expected = deepcopy(activities)
    email = expected["Chess Club"]["participants"].pop(0)

    response = client.delete(
        "/activities/Chess%20Club/unregister", params={"email": email})

    assert response.status_code == 200
    assert response.json() == {
        "message": f"Unregistered {email} from Chess Club"}
    assert client.get("/activities").json() == expected


def test_unregister_unknown_activity_does_not_change_data(client):
    before = deepcopy(activities)

    response = client.delete(
        "/activities/Unknown/unregister",
        params={"email": "michael@mergington.edu"})

    assert response.status_code == 404
    assert response.json() == {"detail": "Activity not found"}
    assert activities == before


def test_unregister_missing_participant_does_not_change_data(client):
    before = deepcopy(activities)

    response = client.delete(
        "/activities/Chess%20Club/unregister",
        params={"email": "missing@mergington.edu"})

    assert response.status_code == 400
    assert response.json() == {
        "detail": "Student is not signed up for this activity"}
    assert activities == before


def test_signup_unregister_and_sign_up_again(client):
    params = {"email": "student+chess@mergington.edu"}
    signup_url = "/activities/Chess%20Club/signup"
    unregister_url = "/activities/Chess%20Club/unregister"
    expected = deepcopy(activities)
    expected["Chess Club"]["participants"].append(params["email"])

    signup = client.post(signup_url, params=params)
    unregister = client.delete(unregister_url, params=params)
    signup_again = client.post(signup_url, params=params)

    assert signup.status_code == 200
    assert unregister.status_code == 200
    assert signup_again.status_code == 200
    assert activities == expected


def test_get_activities_returns_details_without_changing_data(client):
    before = deepcopy(activities)

    response = client.get("/activities")

    assert response.status_code == 200
    assert response.json() == before
    assert response.json()
    for activity in response.json().values():
        assert set(activity) == {
            "description", "schedule", "max_participants", "participants"}
        assert isinstance(activity["description"], str)
        assert isinstance(activity["schedule"], str)
        assert isinstance(activity["max_participants"], int)
        assert isinstance(activity["participants"], list)
        assert all(isinstance(email, str) for email in activity["participants"])
    assert activities == before


def test_signup_adds_participant_only_to_selected_activity(client):
    email = "student+chess@mergington.edu"
    expected = deepcopy(activities)
    expected["Chess Club"]["participants"].append(email)

    response = client.post(
        "/activities/Chess%20Club/signup", params={"email": email})

    assert response.status_code == 200
    assert response.json() == {"message": f"Signed up {email} for Chess Club"}
    assert activities == expected


def test_signup_unknown_activity_does_not_change_data(client):
    before = deepcopy(activities)

    response = client.post(
        "/activities/Unknown/signup",
        params={"email": "student@mergington.edu"})

    assert response.status_code == 404
    assert response.json() == {"detail": "Activity not found"}
    assert activities == before


def test_signup_duplicate_participant_does_not_change_data(client):
    before = deepcopy(activities)
    email = before["Chess Club"]["participants"][0]

    response = client.post(
        "/activities/Chess%20Club/signup", params={"email": email})

    assert response.status_code == 400
    assert response.json() == {"detail": "Student already signed up"}
    assert activities == before


@pytest.mark.parametrize(
    ("method", "action"), [("POST", "signup"), ("DELETE", "unregister")])
def test_missing_email_does_not_change_data(client, method, action):
    before = deepcopy(activities)

    response = client.request(method, f"/activities/Chess%20Club/{action}")

    assert response.status_code == 422
    assert any(
        error["loc"] == ["query", "email"]
        and "required" in error["msg"].lower()
        for error in response.json()["detail"]
    )
    assert activities == before


def test_root_redirects_to_static_index(client):
    response = client.get("/", follow_redirects=False)

    assert response.status_code == 307
    assert response.headers["location"] == "/static/index.html"
