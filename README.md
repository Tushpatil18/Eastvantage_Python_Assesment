# Address Book API (FastAPI)

A minimal, robust API for managing an address book, built with FastAPI, SQLite, and SQLAlchemy.

## Features Built
- **Standard CRUD:** Create, Read, Update, and Delete address records.
- **Geographic Proximity Search:** Given a coordinate and distance, find all addresses within that radius (Calculated accurately using the Haversine formula directly in SQLite).
- **Validation:** Pydantic is used for strict payload validation (e.g. constraints on string length and latitude `[-90, 90]` / longitude `[-180, 180]`).
- **Structured Logging:** Integrated standard Python logging for auditing API requests.
- **Testing:** Contains a full `pytest` suite ensuring everything works natively using an isolated in-memory testing database.
- **API Documentation:** Auto-generated Swagger UI provided natively by FastAPI.

## Code Architecture (For Interview Discussion)
- **`app/main.py`**: The FastAPI application and route endpoints.
- **`app/models.py`**: SQLAlchemy Object-Relational Mapping (ORM) for the `addresses` table.
- **`app/schemas.py`**: Pydantic models acting as Data Transfer Objects (DTOs) for strict request/response validation before data hits the DB.
- **`app/crud.py`**: Encapsulates all Database read/write logic, separating it from the HTTP layer. This makes the code very testable and reusable.
- **`app/database.py`**: Database connection settings. *Key highlight:* A custom `haversine` Python function is registered to the `sqlite3` connection here, allowing complex trigonometric spatial queries to run completely natively in SQLite without needing external extensions like `PostGIS` or `spatialite`.
- **`tests/`**: Unit tests utilizing FastAPI's TestClient. Fixtures are used extensively in `conftest.py` to create isolated mock DB sessions for testing.

---

## How to Execute the App

### Prerequisites
Make sure you have Python 3.10+ installed.

### 1. Setup Virtual Environment & Install Dependencies
Run these terminal commands from the root directory of this project:
```bash
# Create a python virtual environment
python3 -m venv venv

# Activate the virtual environment (Mac/Linux)
source venv/bin/activate
# Or on Windows: venv\Scripts\activate

# Install required packages
pip install -r requirements.txt
```

### 2. Run the Application
Start the local `uvicorn` development server with auto-reload enabled:
```bash
# Ensure you are still in the active virtual environment
uvicorn app.main:app --reload
```
You will see logs indicating the server started normally on `http://127.0.0.1:8000`.

### 3. Explore the API

Open your web browser and navigate to:
**[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)**

This will open the automated interactive Swagger documentation where you can natively test API interactions without writing code or using external tools like Postman:
- `POST /addresses/` to create a new address.
- `GET /addresses/search/proximity` to search for addresses near a geographical coordinate.
  - *Example Search:* Lat: `48.8566`, Lon: `2.3522`, Distance: `20` (Returns locations near Paris).

### 4. Run the Automated Tests
The application is well-tested with `pytest`. To run the unit tests and verify the code against possible regressions:
```bash
# Ensure you are still in the active virtual environment and the root directory
PYTHONPATH=. pytest tests/ -v
```
You will see 7 passing test cases representing standard behaviors and edge cases.
