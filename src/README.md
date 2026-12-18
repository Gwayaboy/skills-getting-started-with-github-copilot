# Mergington High School Activities API

A super simple FastAPI application that allows students to view and sign up for extracurricular activities.

## Features

- View all available extracurricular activities
- See signed-up participants on each activity card, updated after signup or removal
- Unregister a participant using the delete icon beside their email
- Sign up for activities

## Getting Started

Run these commands from the repository root.

1. Install the application and test dependencies:

   ```bash
   python -m pip install -r requirements.txt
   ```

2. Run the application:

   ```bash
   python -m uvicorn src.app:app --reload
   ```

3. Open your browser and go to:
   - API documentation: http://localhost:8000/docs
   - Alternative documentation: http://localhost:8000/redoc

## Running Tests

From the repository root, run:

```bash
python -m pytest tests/test_app.py -v
```

The backend tests live in `tests/`, separate from the application source. They
use pytest and FastAPI's `TestClient`, so no running server is required. Tests
follow Arrange-Act-Assert and use fixtures to isolate and restore the in-memory
activity data for every test.

## API Endpoints

| Method | Endpoint                                                          | Description                                                         |
| ------ | ----------------------------------------------------------------- | ------------------------------------------------------------------- |
| GET    | `/activities`                                                     | Get all activities with their details and current participant count |
| POST   | `/activities/{activity_name}/signup?email=student@mergington.edu` | Sign up for an activity                                             |
| DELETE | `/activities/{activity_name}/unregister?email=student@mergington.edu` | Unregister a participant from an activity                          |

## Data Model

The application uses a simple data model with meaningful identifiers:

1. **Activities** - Uses activity name as identifier:

   - Description
   - Schedule
   - Maximum number of participants allowed
   - List of student emails who are signed up

2. **Students** - Uses email as identifier:
   - Name
   - Grade level

All data is stored in memory, which means data will be reset when the server restarts.
