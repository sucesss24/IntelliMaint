# IntelliMaint – AI-Powered Asset Health Prediction and Predictive Maintenance

## 1. Project Overview

IntelliMaint is an AI-powered predictive maintenance application designed to monitor industrial equipment, predict potential asset failures, estimate Remaining Useful Life (RUL), and generate intelligent maintenance recommendations.

The application combines machine learning, sensor monitoring, Explainable AI (XAI), Generative AI, and real-time communication to help maintenance teams identify equipment risks and plan preventive maintenance.

It provides a centralized platform for managing industrial assets, monitoring sensor readings, predicting equipment health, generating maintenance recommendations, and tracking maintenance activities.

## 2. Key Features

### Authentication and User Management
- Secure user authentication using JWT.
- Role-based access control.
- Admin, Maintenance Manager, and Technician roles.
- Technician registration with Admin approval.
- User approval and account management.

### Asset Management
- Asset registration and management.
- Asset details and operating information.
- Asset health monitoring.
- Asset-wise sensor reading history.

### Sensor Monitoring
- Sensor data ingestion through REST APIs.
- Bulk sensor data upload using CSV.
- Sensor data simulation with normal and degrading operating conditions.
- Monitoring of temperature, vibration, pressure, power, and runtime hours.

### Machine Learning and Predictive Analytics
- Random Forest-based failure probability prediction.
- Asset health score calculation.
- Low, Medium, and High risk classification.
- Remaining Useful Life (RUL) estimation.
- SHAP-based prediction explanations.
- Sensor-based equipment risk assessment.

### AI-Powered Maintenance Recommendations
- Gemini AI-powered maintenance recommendations.
- Deterministic recommendation fallback when Gemini is unavailable.
- Maintenance suggestions based on predicted equipment risks.

### Alerts and Work Order Management
- Automatic alerts for predicted failure risks.
- Alert monitoring and management.
- Work order creation and assignment.
- Work order priority and status tracking.
- Maintenance progress tracking.
- Maintenance history management.

### Real-Time Communication
- WebSocket-based real-time dashboard communication.
- Live dashboard updates through backend WebSocket connections.
- JWT-based WebSocket authentication.

### Dashboard and Analytics
- Interactive dashboard.
- Asset health distribution.
- Asset health trends.
- Failure risk monitoring.
- Upcoming failure information.
- Open work order monitoring.
- Alerts and maintenance activity overview.

### Containerization
- Dockerized React frontend.
- Dockerized FastAPI backend.
- PostgreSQL 18 container.
- Multi-container orchestration using Docker Compose.
- Persistent PostgreSQL storage using Docker volumes.
- Nginx-based frontend hosting.

## 3. Technology Stack

### Frontend
- React.js 19
- JavaScript
- HTML5
- CSS3
- Recharts
- Axios
- WebSockets

### Backend
- Python 3.11
- FastAPI
- SQLAlchemy
- Pydantic
- REST APIs
- JWT Authentication
- WebSocket Communication

### Database
- PostgreSQL 18
- pg8000
- SQLAlchemy ORM

### Machine Learning and AI
- Scikit-learn
- Random Forest Classifier
- Random Forest Regressor
- SHAP
- Google Gemini API

### Containerization and Deployment
- Docker
- Docker Compose
- Docker Desktop
- Nginx

### Development and Testing Tools
- Git and GitHub
- Postman
- VS Code
- Pytest
- pgAdmin

## 4. System Architecture

IntelliMaint follows a full-stack architecture with separate frontend, backend, database, and machine learning components.

1. React frontend provides the user interface and interactive dashboards.
2. Axios communicates with the backend through REST APIs.
3. FastAPI handles authentication, request validation, and business logic.
4. JWT provides authentication and role-based access control.
5. PostgreSQL stores users, assets, sensor readings, predictions, alerts, and work orders.
6. The Random Forest classifier predicts equipment failure probability.
7. The RUL model estimates the remaining useful life of equipment.
8. SHAP explains the contribution of individual sensor readings to predictions.
9. Gemini generates intelligent maintenance recommendations when configured.
10. A deterministic fallback provides recommendations when Gemini is unavailable.
11. The alert service identifies assets requiring maintenance attention.
12. WebSocket communication delivers real-time dashboard updates between the backend and frontend.
13. Docker Compose manages the frontend, backend, and database containers.

## 5. User Roles

### Admin
- Manage application users.
- Approve or reject technician registrations.
- Monitor application operations.
- Access administrative dashboard features.

### Maintenance Manager
- Monitor asset health.
- View sensor readings.
- Generate failure predictions.
- View RUL estimates and prediction explanations.
- Access maintenance recommendations.
- Monitor alerts.
- Create and assign work orders.
- Track maintenance activities.

### Technician
- Access assigned work orders.
- View maintenance task details.
- Update work order progress and status.
- Track assigned maintenance activities.

Public registration creates Technician accounts with Pending approval status. An Admin must approve an account before the user can log in.

## 6. Machine Learning Details

### Sensor Features

The failure prediction model uses the following sensor features:

- Temperature
- Vibration
- Pressure
- Power
- Runtime Hours

### Failure Prediction

The Random Forest classifier predicts the probability of equipment failure.

The selected failure threshold is 0.30.

An asset is flagged for potential failure when its predicted failure probability is greater than or equal to this threshold.

### Risk Classification

| Risk Level | Failure Probability |
|---|---|
| Low | Below 0.30 |
| Medium | 0.30 to below 0.70 |
| High | 0.70 and above |

### Asset Health Score

The application calculates the health score using:

Health Score = (1 - Failure Probability) × 100

A higher health score indicates a lower predicted failure risk.

### Classifier Evaluation

Evaluation on the held-out test dataset using the default 0.50 threshold:

- Accuracy: 70.15%
- Precision: 60.41%
- Recall: 49.58%
- F1 Score: 54.46%

At the selected 0.30 threshold:

- Accuracy: 65.55%
- Precision: 51.41%
- Recall: 78.33%
- F1 Score: 62.08%

The lower threshold improves failure detection recall while increasing false positives.

### Remaining Useful Life (RUL)

A Random Forest Regressor estimates the remaining useful life of equipment in hours and days.

The current synthetic-data evaluation produced:

- MAE: 115.74 hours
- R²: 0.9576

### Explainable AI

SHAP is used to explain the contribution of individual sensor features to model predictions, helping users understand which operating parameters influence predicted equipment failure risk.

**Dataset limitation:** The current models were trained and evaluated using synthetic sensor data. Their performance must be validated using real industrial equipment data before production deployment. The reported metrics represent performance on the current synthetic evaluation dataset and do not establish real-world equipment accuracy.

## 7. Project Structure

```text
IntelliMaint/
│
├── backend/
│   ├── app/
│   │   ├── auth/
│   │   ├── ml/
│   │   ├── models/
│   │   ├── routes/
│   │   │   └── websocket.py
│   │   ├── schemas/
│   │   ├── services/
│   │   │   └── websocket_manager.py
│   │   ├── simulator/
│   │   ├── database.py
│   │   └── main.py
│   │
│   ├── tests/
│   ├── .dockerignore
│   ├── Dockerfile
│   ├── init_db.py
│   ├── generate_failure_dataset.py
│   ├── evaluate_failure_model.py
│   ├── train_rul_model.py
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── services/
│   │   │   └── websocket.js
│   │   ├── App.jsx
│   │   └── App.css
│   │
│   ├── .dockerignore
│   ├── Dockerfile
│   ├── nginx.conf
│   ├── package.json
│   └── package-lock.json
│
├── docker-compose.yml
├── .env.example
├── .gitignore
└── README.md
```

## 8. Installation and Local Development

### Prerequisites

- Python 3.11
- Node.js and npm
- PostgreSQL
- Google Gemini API key (optional)

### Step 1: Clone the Repository

```bash
git clone https://github.com/sucesss24/IntelliMaint.git
cd IntelliMaint
```

### Step 2: Configure Environment Variables

Copy the example environment file:

**Windows PowerShell:**

```powershell
Copy-Item .env.example .\backend\.env
```

Edit `backend/.env` with your PostgreSQL credentials and a secure JWT secret.

Example configuration:

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=intellimaint
DB_USER=postgres
DB_PASSWORD=your_postgresql_password

SECRET_KEY=replace_with_a_secure_random_secret
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

GEMINI_API_KEY=your_gemini_api_key_here
```

The Gemini API key is optional. If Gemini is not configured or unavailable, the application uses its deterministic recommendation fallback.

Do not commit your actual `.env` file, passwords, JWT secrets, or API keys to GitHub.

### Step 3: Create the PostgreSQL Database

Open PostgreSQL or pgAdmin and create a database named:

```sql
CREATE DATABASE intellimaint;
```

Ensure the database username and password match the values in `backend/.env`.

### Step 4: Backend Setup

Open a terminal in the project root:

```powershell
cd backend
```

Create a virtual environment:

```powershell
python -m venv venv
```

Activate it:

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

If PowerShell blocks activation, use:

```powershell
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

### Step 5: Initialize the Database Schema

From the backend directory:

```powershell
python init_db.py
```

This initializes missing database tables using the SQLAlchemy models. It does not replace a versioned database migration system.

### Step 6: Start the Backend

From the backend directory:

```powershell
python -m uvicorn app.main:app --reload
```

Backend URL: http://127.0.0.1:8000

API documentation: http://127.0.0.1:8000/docs

### Step 7: Frontend Setup

Open a second terminal in the project root:

```powershell
cd frontend
```

Install dependencies:

```powershell
npm ci
```

Start the frontend:

```powershell
npm run dev
```

If PowerShell blocks the npm script, use:

```powershell
npm.cmd run dev
```

Frontend URL: http://localhost:5173

## 9. Docker Setup

IntelliMaint also supports containerized execution using Docker Compose.

### Docker Architecture

The application runs using three separate containers:

| Container | Technology | Host Port |
|---|---|---|
| Frontend | React + Nginx | 5173 |
| Backend | FastAPI + Uvicorn | 8000 |
| Database | PostgreSQL 18 | 5433 |

Inside the Docker network, the backend communicates with PostgreSQL using the service hostname `db` and the internal PostgreSQL port `5432`.

### Prerequisites

- Docker Desktop
- Docker Compose
- Docker Desktop running with Linux containers enabled

### Step 1: Configure Environment Variables

Ensure `backend/.env` contains the database credentials, JWT secret, and optional Gemini API key.

The Compose configuration uses this environment file to configure the database and backend.

### Step 2: Build and Start All Containers

Run from the project root:

```powershell
docker compose --env-file .\backend\.env up -d --build
```

This builds the frontend and backend images and starts all three services.

### Step 3: Verify Containers

```powershell
docker compose --env-file .\backend\.env ps
```

Check that the database is healthy and the frontend and backend containers are running.

### Step 4: Access the Dockerized Application

| Component | URL |
|---|---|
| Frontend | http://localhost:5173 |
| Backend | http://localhost:8000 |
| Swagger API Documentation | http://localhost:8000/docs |
| PostgreSQL host connection | localhost:5433 |

### Step 5: View Logs

View all container logs:

```powershell
docker compose --env-file .\backend\.env logs -f
```

View backend logs:

```powershell
docker compose --env-file .\backend\.env logs -f backend
```

### Step 6: Stop and Restart Containers

Stop containers:

```powershell
docker compose --env-file .\backend\.env stop
```

Start containers:

```powershell
docker compose --env-file .\backend\.env up -d
```

Restart containers:

```powershell
docker compose --env-file .\backend\.env restart
```

Remove containers while preserving database storage:

```powershell
docker compose --env-file .\backend\.env down
```

**Database persistence:** PostgreSQL data is stored in a named Docker volume. Avoid `docker compose down -v` unless you intentionally want to delete the database volume.

## 10. Real-Time WebSocket Communication

IntelliMaint implements WebSocket communication for real-time dashboard updates.

### Backend
- WebSocket endpoint implemented in `backend/app/routes/websocket.py`.
- WebSocket connection management handled by `backend/app/services/websocket_manager.py`.
- JWT-based authentication for WebSocket connections.

### Frontend
- WebSocket client implemented in `frontend/src/services/websocket.js`.
- Frontend connects to the backend WebSocket endpoint.
- Real-time dashboard communication is supported without relying exclusively on repeated REST API requests.

The dashboard WebSocket endpoint is:

```text
/api/ws/dashboard
```

The WebSocket connection uses an authentication token.

## 11. API Modules

The backend provides API modules for:

- Authentication and user approval.
- Asset management.
- Dashboard statistics.
- Sensor readings.
- CSV sensor data upload.
- Machine learning predictions.
- Alerts.
- Work orders.
- Sensor simulation.
- Maintenance history.
- WebSocket-based real-time dashboard communication.

Detailed endpoint documentation is available through Swagger UI at `/docs`.

## 12. Running Tests

The backend test suite uses Pytest and FastAPI's test client.

Install the testing dependencies if they are not already installed:

```powershell
python -m pip install pytest httpx
```

From the backend directory, run:

```powershell
python -m pytest -v
```

**Previously verified backend test results:**

- 33 tests passed.
- Authentication and authorization tests.
- Asset management and validation tests.
- Prediction API tests.
- Failure threshold tests.
- Invalid and non-finite sensor input tests.

## 13. Demo Login Credentials

The following demo accounts are available for project evaluation.

| Role | Email |
|---|---|
| Admin | admin01@example.com |
| Technician | tech01@example.com |
| Maintenance Manager | manager01@example.com |

The corresponding demo passwords should be provided to the authorized reviewer separately.

### Login Instructions

1. Open the IntelliMaint application.
2. Enter the email address and password for the required role.
3. Click Sign In.
4. Explore the features available for that role.

These accounts are intended for project demonstration and academic evaluation.

## 14. Future Enhancements

- Integration with real industrial IoT sensors.
- Real-world equipment dataset collection and model retraining.
- MQTT integration for industrial IoT sensor communication.
- Advanced predictive maintenance analytics.
- Production monitoring and model performance tracking.
- Cloud deployment and scalable infrastructure.
- Advanced historical maintenance analytics.

## 15. Conclusion

IntelliMaint combines machine learning, Explainable AI, Generative AI, real-time communication, and full-stack development to support predictive maintenance in industrial environments.

The application provides equipment health monitoring, failure risk prediction, Remaining Useful Life estimation, explainable predictions, intelligent maintenance recommendations, automatic alerts, and maintenance workflow management through a unified platform.

By integrating React, FastAPI, PostgreSQL, machine learning models, WebSockets, and Docker, IntelliMaint provides a modular foundation for intelligent industrial asset monitoring and predictive maintenance.