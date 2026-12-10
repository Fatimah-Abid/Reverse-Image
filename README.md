
# Reverse Image Search for E-commerce

A Python-based reverse image search system that finds visually
similar catalog images and returns associated product details.

## Features

- PostgreSQL product catalog
- Flask REST API for product CRUD operations
- ResNet-50 feature extraction
- 2048-dimensional image embeddings
- Cosine similarity ranking
- FastAPI image upload endpoint
- Product name, ID, brand and price in search results
- Configurable top-k and similarity threshold

## Tech Stack

Python, Flask, FastAPI, PostgreSQL, SQLAlchemy, PyTorch,
Torchvision, ResNet-50, NumPy and Pillow.

## Setup

1. Create and activate a Python virtual environment.
2. Install dependencies:

   `python -m pip install -r requirements.txt`

3. Configure the PostgreSQL connection in `.env` using
   the DATABASE_URL variable.
4. Generate catalog embeddings:

   `python scripts/generate_embeddings.py`

5. Start the Flask CRUD API in one terminal:

   `python run.py`

6. Start the image search API in another terminal:

   `uvicorn search_api:app --reload --port 8000`

7. Open the interactive API documentation:

   `http://127.0.0.1:8000/docs`

## Image Search Endpoint

POST `/search-image`

Upload an image using the `file` form field.

Optional query parameters:

- `top_k`: Number of results (default: 3)
- `min_similarity`: Minimum cosine similarity score (default: 0.0)

Example:

`POST http://127.0.0.1:8000/search-image?top_k=3&min_similarity=0.2`

## Product CRUD Endpoints

- GET `/health`
- GET `/products`
- GET `/products/<product_id>`
- POST `/products`
- PUT `/products/<product_id>`
- DELETE `/products/<product_id>`

These Flask endpoints run on port 5000.

## How It Works

1. Catalog images are processed by pretrained ResNet-50.
2. The final classification layer is removed to obtain
   2048-dimensional feature vectors.
3. Embeddings are normalized and saved locally.
4. An uploaded query image is processed in the same way.
5. Cosine similarity ranks catalog images.
6. Image paths are matched with PostgreSQL product records.

## Limitations

- Similarity scores are not probabilities or accuracy percentages.
- Results depend on catalog size and image quality.
- Missing database image mappings may produce a null product.
- Embeddings must be regenerated when catalog images change.
- Product matching is based on exact image-path mappings.

## Future Improvements

- Automated embedding updates when products are added
- More extensive testing on unseen images
- Better product-image management
- Frontend integration
- Deployment and production configuration
