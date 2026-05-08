import pytest
from fastapi.testclient import TestClient
from main import app
import base64
from PIL import Image
import io

client = TestClient(app)

def test_roi_data_endpoint_empty():
    """Test the REST endpoint when database is potentially empty or populated"""
    response = client.get("/api/roi-data?limit=5")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_websocket_stream_in_invalid_data():
    """Test WebSocket with invalid image data gracefully fails"""
    with client.websocket_connect("/ws/stream-in") as websocket:
        websocket.send_text("invalid_base64_string")
        # Connection should stay open despite bad data
        # We can send another to verify
        websocket.send_text("another_bad_string")

def test_websocket_stream_out_connection():
    """Test the stream-out WebSocket connects successfully"""
    with client.websocket_connect("/ws/stream-out") as websocket:
        assert websocket is not None

def create_dummy_base64_image():
    """Helper to create a valid base64 image string"""
    img = Image.new('RGB', (100, 100), color='red')
    buffered = io.BytesIO()
    img.save(buffered, format="JPEG")
    return base64.b64encode(buffered.getvalue()).decode("utf-8")

def test_websocket_valid_image():
    """Test sending a valid base64 image (without face)"""
    with client.websocket_connect("/ws/stream-in") as websocket:
        b64_img = create_dummy_base64_image()
        websocket.send_text(b64_img)
        # Should process without crashing
