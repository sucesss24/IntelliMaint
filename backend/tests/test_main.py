
from fastapi.testclient import TestClient

from app.main import app
from app.auth.security import create_access_token


client = TestClient(app)


def test_home_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Welcome to IntelliMaint API"
    }


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy"
    }


def test_current_user_requires_authentication():
    response = client.get("/api/auth/me")

    assert response.status_code == 401


def test_assets_require_authentication():
    response = client.get("/api/assets/")

    assert response.status_code == 401


def test_work_orders_require_authentication():
    response = client.get("/api/work-orders/")

    assert response.status_code == 401


def test_get_nonexistent_asset():
    response = client.get("/api/assets/999999")

    assert response.status_code == 401


def test_get_nonexistent_asset_with_invalid_token():
    response = client.get(
        "/api/assets/999999",
        headers={"Authorization": "Bearer invalid-token"}
    )

    assert response.status_code == 401


def test_get_nonexistent_asset_with_authentication():
    token = create_access_token({
        "sub": "1",
        "role": "Admin"
    })

    response = client.get(
        "/api/assets/999999",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Asset not found"


def test_create_asset_requires_authentication():
    response = client.post(
        "/api/assets/",
        json={
            "name": "",
            "asset_type": "Pump",
            "location": "Factory A"
        }
    )

    assert response.status_code == 401


def test_create_asset_with_invalid_data():
    token = create_access_token({
        "sub": "1",
        "role": "Admin"
    })

    response = client.post(
        "/api/assets/",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "name": "",
            "asset_type": "Pump",
            "location": "Factory A"
        }
    )

    assert response.status_code == 422


def test_create_asset_success():
    token = create_access_token({
        "sub": "1",
        "role": "Admin"
    })
    headers = {"Authorization": f"Bearer {token}"}

    response = client.post(
        "/api/assets/",
        headers=headers,
        json={
            "name": "Pytest Test Pump",
            "asset_type": "Industrial Pump",
            "location": "Factory Test Area"
        }
    )

    assert response.status_code == 201
    assert response.json()["name"] == "Pytest Test Pump"

    asset_id = response.json()["id"]

    cleanup = client.delete(
        f"/api/assets/{asset_id}",
        headers=headers
    )

    assert cleanup.status_code == 200


def test_asset_rejects_whitespace_only_name():
    token = create_access_token({
        "sub": "1",
        "role": "Admin"
    })

    response = client.post(
        "/api/assets/",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "name": "   ",
            "asset_type": "Industrial Pump",
            "location": "Factory A"
        }
    )

    assert response.status_code == 422


def test_asset_fields_are_trimmed():
    token = create_access_token({
        "sub": "1",
        "role": "Admin"
    })
    headers = {"Authorization": f"Bearer {token}"}

    response = client.post(
        "/api/assets/",
        headers=headers,
        json={
            "name": "  Test Trim Pump  ",
            "asset_type": "  Industrial Pump  ",
            "location": "  Factory A  "
        }
    )

    assert response.status_code == 201
    assert response.json()["name"] == "Test Trim Pump"
    assert response.json()["asset_type"] == "Industrial Pump"
    assert response.json()["location"] == "Factory A"

    asset_id = response.json()["id"]

    cleanup = client.delete(
        f"/api/assets/{asset_id}",
        headers=headers
    )

    assert cleanup.status_code == 200


def test_prediction_rejects_negative_sensor_readings():
    token = create_access_token({
        "sub": "1",
        "role": "Admin"
    })

    response = client.post(
        "/api/assets/8/predict",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "temperature": -500,
            "vibration": -10,
            "pressure": -100,
            "power": -5,
            "runtime_hours": -100
        }
    )

    assert response.status_code == 422


def test_prediction_history_for_nonexistent_asset():
    token = create_access_token({
        "sub": "1",
        "role": "Admin"
    })

    response = client.get(
        "/api/assets/999999/predictions",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Asset not found"


def test_technician_cannot_create_asset():
    token = create_access_token({
        "sub": "3",
        "role": "Technician"
    })

    response = client.post(
        "/api/assets/",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "name": "Unauthorized Test Pump",
            "asset_type": "Industrial Pump",
            "location": "Factory A"
        }
    )

    assert response.status_code == 403
    assert response.json()["detail"] == (
        "You do not have permission to access this resource"
    )


def test_technician_cannot_generate_prediction():
    token = create_access_token({
        "sub": "3",
        "role": "Technician"
    })

    response = client.post(
        "/api/assets/8/predict",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "temperature": 75,
            "vibration": 4.5,
            "pressure": 100,
            "power": 12,
            "runtime_hours": 5000
        }
    )

    assert response.status_code == 403


def test_technician_cannot_delete_asset():
    token = create_access_token({
        "sub": "3",
        "role": "Technician"
    })

    response = client.delete(
        "/api/assets/8",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 403


def test_manager_can_create_asset():
    token = create_access_token({
        "sub": "2",
        "role": "Maintenance Manager"
    })
    headers = {"Authorization": f"Bearer {token}"}

    response = client.post(
        "/api/assets/",
        headers=headers,
        json={
            "name": "Pytest Manager Test Pump",
            "asset_type": "Industrial Pump",
            "location": "Factory Test Area"
        }
    )

    assert response.status_code == 201
    assert response.json()["name"] == "Pytest Manager Test Pump"

    asset_id = response.json()["id"]

    admin_token = create_access_token({
        "sub": "1",
        "role": "Admin"
    })

    cleanup = client.delete(
        f"/api/assets/{asset_id}",
        headers={"Authorization": f"Bearer {admin_token}"}
    )

    assert cleanup.status_code == 200


def test_manager_cannot_delete_asset():
    token = create_access_token({
        "sub": "2",
        "role": "Maintenance Manager"
    })

    response = client.delete(
        "/api/assets/8",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 403


def test_manager_can_generate_prediction(monkeypatch):
    from app.database import SessionLocal
    from app.models import Prediction

    token = create_access_token({
        "sub": "2",
        "role": "Maintenance Manager"
    })
    headers = {"Authorization": f"Bearer {token}"}

    class FakePredictionService:
        def predict(self, sensor_data):
            return {
                "failure_probability": 0.2,
                "health_score": 80.0,
                "risk_level": "low",
                "remaining_useful_life_hours": 2400.0,
                "remaining_useful_life_days": 100.0,
                "failure_predicted": False
            }

    class FakeRecommendationService:
        def generate_recommendation(
            self, readings, prediction, asset_name
        ):
            return "Test maintenance recommendation"

    monkeypatch.setattr(
        "app.routes.assets.get_prediction_service",
        lambda: FakePredictionService()
    )

    monkeypatch.setattr(
        "app.routes.assets.MaintenanceRecommendationService",
        FakeRecommendationService
    )

    asset_id = None
    prediction_id = None

    try:
        # Create a temporary active asset
        create_response = client.post(
            "/api/assets/",
            headers=headers,
            json={
                "name": "Pytest Prediction Test Pump",
                "asset_type": "Industrial Pump",
                "location": "Factory Test Area"
            }
        )

        assert create_response.status_code == 201, create_response.text
        asset_id = create_response.json()["id"]

        # Generate prediction
        response = client.post(
            f"/api/assets/{asset_id}/predict",
            headers=headers,
            json={
                "temperature": 75,
                "vibration": 4.5,
                "pressure": 100,
                "power": 12,
                "runtime_hours": 5000
            }
        )

        assert response.status_code == 200, response.text

        result = response.json()
        prediction_id = result["prediction_id"]

        assert result["asset_id"] == asset_id
        assert result["prediction"]["failure_probability"] == 0.2
        assert result["prediction"]["health_score"] == 80.0

    finally:
        # Remove the test prediction
        if prediction_id is not None:
            db = SessionLocal()
            try:
                db.query(Prediction).filter(
                    Prediction.id == prediction_id
                ).delete(synchronize_session=False)
                db.commit()
            finally:
                db.close()

        # Deactivate the temporary test asset
        if asset_id is not None:
            admin_token = create_access_token({
                "sub": "1",
                "role": "Admin"
            })

            cleanup = client.delete(
                f"/api/assets/{asset_id}",
                headers={
                    "Authorization": f"Bearer {admin_token}"
                }
            )

            assert cleanup.status_code == 200, cleanup.text


def test_manager_can_view_assets():
    token = create_access_token({
        "sub": "2",
        "role": "Maintenance Manager"
    })

    response = client.get(
        "/api/assets/",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_technician_can_view_assets():
    token = create_access_token({
        "sub": "3",
        "role": "Technician"
    })

    response = client.get(
        "/api/assets/",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_technician_can_view_work_orders():
    token = create_access_token({
        "sub": "3",
        "role": "Technician"
    })

    response = client.get(
        "/api/work-orders/",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert isinstance(response.json(), list)
