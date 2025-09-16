import pytest
import sys
import os

# Add the src directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from app import create_app


@pytest.fixture
def app():
    """Create a test app."""
    app = create_app("testing")
    return app


@pytest.fixture
def client(app):
    """Create a test client."""
    return app.test_client()


def test_app_creation(app):
    """Test that the app can be created."""
    assert app is not None
    assert app.config["TESTING"] is True


def test_health_endpoint(client):
    """Test the health check endpoint."""
    response = client.get("/api/health")
    assert response.status_code == 200

    data = response.get_json()
    assert data["success"] is True
    assert data["data"]["status"] == "healthy"
    assert data["data"]["version"] == "1.0.0"


def test_404_handling(client):
    """Test that 404 errors are handled."""
    response = client.get("/nonexistent")
    assert response.status_code == 404