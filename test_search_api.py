
from pathlib import Path

from fastapi.testclient import TestClient

from search_api import app

client = TestClient(app)


def test_home_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["status"] == "success"


def test_invalid_image_upload():
    response = client.post(
        "/search-image",
        files={
            "file": (
                "wrong.txt",
                b"This is not an image",
                "text/plain",
            )
        },
    )

    assert response.status_code == 400


def test_valid_catalog_image():
    image_path = Path("data/images/bag.jpg")
    assert image_path.exists(), "Test image is missing"

    with image_path.open("rb") as image:
        response = client.post(
            "/search-image?top_k=3",
            files={
                "file": (
                    "bag.jpg",
                    image,
                    "image/jpeg",
                )
            },
        )

    assert response.status_code == 200

    data = response.json()
    assert data["results_count"] == 3
    assert data["results"][0]["product"]["product_name"] == "Leather Handbag"

