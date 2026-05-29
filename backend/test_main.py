from fastapi.testclient import TestClient
from main import app
import os

client = TestClient(app)

def test_read_main():
    response = client.get("/")
    assert response.status_code == 200
    assert "DropIt" in response.text

def test_upload_and_download_file():
    # Test upload
    file_content = b"Hello, World! This is a test file."
    files = {"file": ("test.txt", file_content, "text/plain")}
    response = client.post("/upload", files=files)
    
    assert response.status_code == 200
    data = response.json()
    assert "id" in data
    assert data["original_name"] == "test.txt"
    
    file_id = data["id"]
    
    # Test download
    download_response = client.get(f"/file/{file_id}")
    assert download_response.status_code == 200
    assert download_response.content == file_content
