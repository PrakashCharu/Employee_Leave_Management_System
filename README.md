# Employee Leave Management System

## Project Overview

The **Employee Leave Management System** is a full-stack web application developed using Python and Flask to simplify employee leave management within an organization.

The system provides separate functionalities for Administrators and Employees. Employees can submit leave requests, view their leave history, edit or cancel pending requests, and track request statuses. Administrators can view all employee leave requests, filter records, and approve or reject pending requests with comments.

The application follows a **two-application architecture**, separating the Flask REST API backend from the Flask client application. Communication between the two applications takes place through HTTP requests using JWT-based authentication.

## Key Features

### Employee
- Secure login and session-based access.
- Submit new leave requests.
- View personal leave history and request statuses.
- Edit or cancel pending leave requests.
- View comments added by Administrators.

### Administrator
- View leave requests from all employees.
- Filter requests by status and employee ID.
- Approve or reject pending leave requests.
- Add comments when making leave decisions.

### System Features
- Role-based authentication and authorization.
- Password hashing for secure credential storage.
- JWT-based API authentication.
- Server-side session management.
- Input validation and leave date validation.
- Caching for improved API response performance.
- Application logging with rotating log files.
- Automated testing using Pytest.

## Technology Stack

| Component | Technologies |
|---|---|
| Backend | Python, Flask, Flask REST API |
| Frontend | HTML, CSS, Bootstrap, JavaScript, jQuery |
| Database | SQLite, Flask-SQLAlchemy |
| Authentication | Flask-JWT-Extended, Werkzeug |
| Session Management | Flask-Session |
| Database Migrations | Flask-Migrate |
| Caching | Flask-Caching |
| API Communication | Requests, Fetch API |
| Testing | Pytest, pytest-flask |
| Version Control | Git and GitHub |

## Project Architecture

The application consists of two independently runnable Flask applications:

1. **API Application (`api_app`)** – Handles database operations, authentication, authorization, leave management logic, validation, caching, and JSON responses.
2. **Client Application (`client_app`)** – Handles user interfaces, page navigation, server-side sessions, and communication with the backend API.

### Application Workflow

Browser → Flask Client Application → HTTP Requests with JWT → Flask REST API → SQLAlchemy → SQLite Database

The client application does not directly access the database. All database operations are performed by the backend API.

## Project Structure

```text
EmployeeLeaveManagementSystem/
│
├── api_app/
│   ├── app/
│   │   ├── models/
│   │   │   ├── employee.py
│   │   │   ├── leave_request.py
│   │   │   └── __init__.py
│   │   │
│   │   ├── routes/
│   │   │   ├── auth.py
│   │   │   ├── leaves.py
│   │   │   ├── health.py
│   │   │   └── __init__.py
│   │   │
│   │   ├── utils/
│   │   │   └── logger.py
│   │   ├── tests/
│   │   │   ├── conftest.py
│   │   │   └── test_api.py
│   │   ├── config.py
│   │   ├── extensions.py
│   │   └── __init__.py
│   │
│   ├── migrations/
│   ├── logs/
│   ├── create_users.py
│   └── run.py
│
├── client_app/
│   ├── app/
│   │   ├── services/
│   │   │   └── api_service.py
│   │   ├── templates/
│   │   │   ├── base.html
│   │   │   ├── login.html
│   │   │   └── dashboard.html
│   │   ├── static/
│   │   │   ├── css/
│   │   │   │   └── style.css
│   │   │   ├── js/
│   │   │   │   └── dashboard.js
│   │   │   └── images/
│   │   ├── config.py
│   │   ├── routes.py
│   │   └── __init__.py
│   ├── tests/
│   │   └── test_client.py
│   └── run.py
│
├── screenshots/
├── .env.example
├── .gitignore
├── pytest.ini
├── requirements.txt
└── README.md
```

## Installation and Setup

### Prerequisites
- Python 3.10 or later.
- pip package manager.
- Git (optional, for cloning the repository).

### 1. Clone the Repository

```bash
git clone <repository-url>
cd EmployeeLeaveManagementSystem
```

### 2. Create and Activate Virtual Environment

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root using `.env.example` as a reference.

Configure the following variables with appropriate values:

- `SECRET_KEY`
- `JWT_SECRET_KEY`
- `DATABASE_URL`
- `CLIENT_SECRET_KEY`
- `API_BASE_URL`

Use strong, randomly generated secret keys. Do not commit the `.env` file to version control.

### 5. Initialize the Database

Navigate to the API application:

```powershell
cd api_app
```

Run the database migrations:

```powershell
python -m flask --app run db upgrade
```

Create Administrator and Employee accounts:

```powershell
python create_users.py
```

Follow the prompts to create the required accounts.

### 6. Run the Applications

Start the backend API in the first terminal:

```powershell
cd api_app
python run.py
```

The API runs at:

`http://127.0.0.1:5001`

Start the client application in a second terminal:

```powershell
cd client_app
python run.py
```

The client runs at:

`http://127.0.0.1:5000`

Open the client application in your browser:

`http://127.0.0.1:5000`

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/auth/login` | Authenticate a user |
| GET | `/api/auth/me` | Retrieve authenticated user details |
| GET | `/api/leaves` | Retrieve leave requests |
| POST | `/api/leaves` | Create a leave request |
| GET | `/api/leaves/<id>` | Retrieve a specific leave request |
| PUT/PATCH | `/api/leaves/<id>` | Update a pending leave request |
| DELETE | `/api/leaves/<id>` | Cancel a pending leave request |
| PATCH | `/api/leaves/<id>/decision` | Approve or reject a leave request |
| GET | `/api/health` | Check API availability |

Protected endpoints require a valid JWT access token.

## Running Automated Tests

The project includes automated tests for API functionality, authentication, role-based permissions, leave management operations, and client routes.

Run the test suite from the project root:

```powershell
pytest
```

The test suite uses an isolated in-memory SQLite database for API tests.

## Security and Validation

- Passwords are stored as secure hashes rather than plain text.
- JWT tokens are stored in server-side client sessions and are not exposed to browser JavaScript.
- Employees can access and modify only their own pending leave requests.
- Only Administrators can approve or reject leave requests.
- Leave dates and request statuses are validated.
- Sensitive configuration values are maintained in environment variables.

## Future Enhancements

- Email notifications for leave request updates.
- Advanced leave balance and reporting features.
- Multiple leave policies and organizational departments.
- Enhanced dashboard analytics.

---

**Project:** Employee Leave Management System  
**Backend:** Flask REST API  
**Frontend:** Flask Client Application  
**Database:** SQLite