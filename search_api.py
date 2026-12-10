
from pathlib import Path

import numpy as np
import torch
from PIL import Image, UnidentifiedImageError
from fastapi import FastAPI, File, HTTPException, Query, UploadFile
from torchvision.models import resnet50, ResNet50_Weights

from app import create_app
from app.models.models import Product

PROJECT_ROOT = Path(__file__).resolve().parent
EMBEDDINGS_FILE = (
    PROJECT_ROOT / "data" / "embeddings" / "product_embeddings.npz"
)

app = FastAPI(
    title="Reverse Image Search API",
    description="Find visually similar products using ResNet-50 embeddings.",
    version="1.0.0",
)

flask_app = create_app()

if not EMBEDDINGS_FILE.exists():
    raise FileNotFoundError(
        "Embeddings missing. Run scripts/generate_embeddings.py first."
    )

with np.load(EMBEDDINGS_FILE) as saved:
    catalog_paths = saved["image_paths"].copy()
    catalog_embeddings = saved["embeddings"].copy()

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
weights = ResNet50_Weights.DEFAULT

model = resnet50(weights=weights)
model.fc = torch.nn.Identity()
model = model.to(device)
model.eval()

preprocess = weights.transforms()


@app.get("/")
def home():
    return {
        "status": "success",
        "message": "Reverse Image Search API is running",
        "catalog_images": len(catalog_paths),
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "database": "Configured through Flask SQLAlchemy",
        "embedding_count": len(catalog_paths),
    }


@app.post("/search-image")
def search_image(
    file: UploadFile = File(...),
    top_k: int = Query(default=3, ge=1, le=20),
    min_similarity: float = Query(default=0.0, ge=-1.0, le=1.0),
):
    if not catalog_paths.size:
        raise HTTPException(
            status_code=503,
            detail="The image catalog is empty."
        )

    if top_k > len(catalog_paths):
        raise HTTPException(
            status_code=400,
            detail=f"top_k cannot exceed {len(catalog_paths)} catalog images."
        )

    try:
        with Image.open(file.file) as image:
            image = image.convert("RGB")
            image_tensor = preprocess(image).unsqueeze(0).to(device)

    except (UnidentifiedImageError, OSError, ValueError):
        raise HTTPException(
            status_code=400,
            detail="Upload a valid JPG, PNG, or supported image file."
        )
    finally:
        file.file.close()

    with torch.inference_mode():
        query_embedding = model(image_tensor)
        query_embedding = torch.nn.functional.normalize(
            query_embedding, p=2, dim=1
        ).cpu().numpy()[0]

    scores = catalog_embeddings @ query_embedding
    ranked_indices = np.argsort(scores)[::-1]

    results = []

    # Fetch products once, then match their image paths.
    with flask_app.app_context():
        products = Product.query.all()
        products_by_image = {
            str(product.image_url): product
            for product in products
            if product.image_url
        }

        for index in ranked_indices:
            score = float(scores[index])

            if score < min_similarity:
                continue

            image_path = str(catalog_paths[index])
            product = products_by_image.get(image_path)

            product_details = None
            if product:
                product_details = {
                    "product_id": product.product_id,
                    "product_name": product.product_name,
                    "brand": product.brand,
                    "price": float(product.price),
                    "category_id": product.category_id,
                }

            results.append({
                "product": product_details,
                "image_path": image_path,
                "similarity": round(score, 4),
            })

            if len(results) >= top_k:
                break

    return {
        "query_filename": file.filename,
        "results_count": len(results),
        "results": results,
    }
