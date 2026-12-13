# IntelliMaint - AI-Powered Asset Health Prediction and Predictive Maintenance

## 1. Project Overview

IntelliMaint is an AI-powered predictive maintenance application designed to monitor industrial equipment, predict potential asset failures, estimate Remaining Useful Life (RUL), and generate intelligent maintenance recommendations.

The application combines machine learning, sensor monitoring, explainable AI, and generative AI to help maintenance teams identify equipment risks and plan preventive maintenance.

## 2. Key Features

- User authentication with role-based access control.
- Technician registration with Admin approval.
- Asset registration and asset management.
- Sensor data ingestion through REST APIs.
- Bulk sensor data upload using CSV.
- Sensor data simulation with normal and degrading operating conditions.
- Machine learning-based failure probability prediction.
- Asset health score and risk classification.
- Remaining Useful Life (RUL) estimation.
- SHAP-based prediction explanations.
- Gemini AI-powered maintenance recommendations with deterministic fallback.
- Automatic alerts for predicted failure risks.
- Work order creation, assignment, and status tracking.
- Maintenance history tracking.
- Interactive dashboard with asset health distribution, trends, alerts, and work orders.

## 3. Technology Stack

### Frontend
- React.js
- JavaScript
- HTML5
- CSS3
- Recharts
- Axios

### Backend
- Python 3.11
- FastAPI
- SQLAlchemy
- Pydantic
- REST APIs

### Database
- PostgreSQL
- pg8000

### Machine Learning and AI
- Scikit-learn
- Random Forest Classifier
- Random Forest Regressor
- SHAP
- Google Gemini API

### Development and Testing Tools
- Git and GitHub
- Postman
- VS Code
- Pytest

## 4. System Architecture

The application follows a full-stack architecture:

1. React frontend provides the user interface.
2. FastAPI handles authentication, validation, and business logic.
3. PostgreSQL stores assets, sensor readings, predictions, alerts, users, and work orders.
4. The Random Forest classifier predicts equipment failure probability.
5. The RUL model estimates remaining useful life.
6. SHAP explains the contribution of individual sensor readings.
7. Gemini generates maintenance recommendations when configured.
8. A deterministic fallback provides recommendations when Gemini is unavailable.
9. Alerts and work orders help maintenance teams take preventive action.

## 5. User Roles

- **Admin:** Manages users and application operations, including technician account approvals.
- **Maintenance Manager:** Monitors asset health, generates predictions, and manages maintenance activities.
- **Technician:** Views work orders and updates maintenance progress.

Public registration creates Technician accounts with Pending approval status. An Admin must approve an account before the user can log in.

## 6. Machine Learning Details

The failure prediction model uses the following sensor features:

- Temperature
- Vibration
- Pressure
- Power
- Runtime Hours

The Random Forest classifier predicts the probability of equipment failure.

### Prediction Threshold

The selected failure threshold is 0.30.

An asset is flagged for potential failure when its predicted failure probability is greater than or equal to this threshold.

Risk classification:

- Low: Below 0.30
- Medium: 0.30 to below 0.70
- High: 0.70 and above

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

**Dataset limitation:** The current model was trained and evaluated using synthetic sensor data. Its performance must be validated using real industrial equipment data before production deployment.

### Remaining Useful Life

A Random Forest Regressor estimates remaining useful life in hours and days.

The current synthetic-data evaluation produced:

- MAE: 115.74 hours
- RÂ²: 0.9576

These results reflect the synthetic dataset and do not establish real-world equipment accuracy.

## 7. Project Structure

```text
IntelliMaint/
â”œâ”€â”€ backend/
â”‚   â”œâ”€â”€ app/
â”‚   â”‚   â”œâ”€â”€ auth/
â”‚   â”‚   â”œâ”€â”€ ml/
â”‚   â”‚   â”œâ”€â”€ models/
â”‚   â”‚   â”œâ”€â”€ routes/
â”‚   â”‚   â”œâ”€â”€ schemas/
â”‚   â”‚   â”œâ”€â”€ services/
â”‚   â”‚   â”œâ”€â”€ simulator/
â”‚   â”‚   â”œâ”€â”€ database.py
â”‚   â”‚   â””â”€â”€ main.py
â”‚   â”œâ”€â”€ tests/
â”‚   â”œâ”€â”€ init_db.py
â”‚   â”œâ”€â”€ generate_failure_dataset.py
â”‚   â”œâ”€â”€ evaluate_failure_model.py
â”‚   â”œâ”€â”€ train_rul_model.py
â”‚   â””â”€â”€ requirements.txt
â”‚
â”œâ”€â”€ frontend/
â”‚   â”œâ”€â”€ src/
â”‚   â”‚   â”œâ”€â”€ components/
â”‚   â”‚   â”œâ”€â”€ services/
â”‚   â”‚   â”œâ”€â”€ App.jsx
â”‚   â”‚   â””â”€â”€ App.css
â”‚   â”œâ”€â”€ package.json
â”‚   â””â”€â”€ package-lock.json
â”‚
â”œâ”€â”€ .env.example
â”œâ”€â”€ .gitignore
â””â”€â”€ README.md
```

## 8. Installation and Setup

### Prerequisites

- Python 3.11
- Node.js and npm
- PostgreSQL
- Google Gemini API key (optional)

### Step 1: Clone the Repository

```bash
git clone <your-repository-url>
cd IntelliMaint
```

### Step 2: Configure Environment Variables

Create a backend environment file by copying the example:

**Windows PowerShell:**

```powershell
Copy-Item .env.example .\backend\.env
```

Edit `backend/.env` with your PostgreSQL credentials and a secure JWT secret.

Example:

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

The Gemini API key is optional. If it is not configured or the Gemini service is unavailable, the application uses its deterministic recommendation fallback.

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

If PowerShell blocks script activation, use the virtual environment's Python executable directly:

```powershell
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

If activation succeeds, install dependencies using:

```powershell
pip install -r requirements.txt
```

### Step 5: Initialize the Database Schema

From the backend directory, run:

```powershell
python init_db.py
```

This initializes missing database tables using the SQLAlchemy models. It does not replace a versioned database migration system.

### Step 6: Start the Backend

From the backend directory:

```powershell
python -m uvicorn app.main:app --reload
```

Backend URL:

http://127.0.0.1:8000

API documentation:

http://127.0.0.1:8000/docs

### Step 7: Frontend Setup

Open a second terminal in the project root:

```powershell
cd frontend
```

Install frontend dependencies:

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

Frontend URL:

http://localhost:5173

## 9. Running Tests

The backend test suite uses Pytest and FastAPI's test client.

Install the testing dependencies if they are not already installed:

```powershell
python -m pip install pytest httpx2
```

From the backend directory, run:

```powershell
python -m pytest -v
```

Current verified backend test results:

- 33 tests passed.
- Authentication and authorization tests.
- Asset management and validation tests.
- Prediction API tests.
- Failure threshold tests.
- Invalid and non-finite sensor input tests.

## 10. API Modules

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

Detailed endpoint documentation is available through Swagger UI at `/docs`.

## 11. Future Enhancements

- Integration with real industrial IoT sensors.
- Real-world equipment dataset collection and model retraining.
- Real-time monitoring using WebSockets or MQTT.
- Advanced predictive maintenance analytics.
- Docker-based deployment.
- Production monitoring and model performance tracking.

## 12. Conclusion

IntelliMaint combines machine learning, explainable AI, and generative AI to support predictive maintenance in industrial environments. It provides equipment health monitoring, failure risk prediction, useful-life estimation, intelligent recommendations, and maintenance workflow management through a unified full-stack application.


