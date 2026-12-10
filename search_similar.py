from pathlib import Path

import numpy as np
import torch
from PIL import Image
from torchvision.models import resnet50, ResNet50_Weights

PROJECT_ROOT = Path(__file__).resolve().parents[1]
IMAGE_DIR = PROJECT_ROOT / "data" / "images"
EMBEDDINGS_FILE = PROJECT_ROOT / "data" / "embeddings" / "product_embeddings.npz"

# Load saved catalog embeddings
saved = np.load(EMBEDDINGS_FILE)
catalog_paths = saved["image_paths"]
catalog_embeddings = saved["embeddings"]

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# Load the same pretrained model used to create catalog embeddings
weights = ResNet50_Weights.DEFAULT
model = resnet50(weights=weights)
model.fc = torch.nn.Identity()
model = model.to(device)
model.eval()
preprocess = weights.transforms()


def search_similar(image_name, top_k=3):
    query_path = IMAGE_DIR / image_name

    if not query_path.is_file():
        print(f"Image not found: {query_path}")
        return

    with Image.open(query_path) as image:
        image = preprocess(image.convert("RGB")).unsqueeze(0).to(device)

    with torch.inference_mode():
        query_embedding = model(image)
        query_embedding = torch.nn.functional.normalize(
            query_embedding, p=2, dim=1
        ).cpu().numpy()[0]

    # Compare query against all catalog embeddings
    scores = catalog_embeddings @ query_embedding
    ranked_indices = np.argsort(scores)[::-1][:top_k]

    print(f"\nQuery image: {image_name}")
    print("-" * 45)

    for rank, index in enumerate(ranked_indices, start=1):
        print(
            f"{rank}. {catalog_paths[index]} "
            f"| Similarity: {scores[index]:.4f}"
        )


if __name__ == "__main__":
    search_similar("denim.jpg", top_k=3)