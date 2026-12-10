
from pathlib import Path

import numpy as np
import torch
from PIL import Image
from torchvision.models import resnet50, ResNet50_Weights


# Project folders
PROJECT_ROOT = Path(__file__).resolve().parents[1]
IMAGE_DIR = PROJECT_ROOT / "data" / "images"
OUTPUT_DIR = PROJECT_ROOT / "data" / "embeddings"
OUTPUT_FILE = OUTPUT_DIR / "product_embeddings.npz"

# Use GPU if available; otherwise use CPU
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print("Using device:", device)

# Load pretrained ResNet-50
weights = ResNet50_Weights.DEFAULT
model = resnet50(weights=weights)

# Remove the final classification layer to extract image features
model.fc = torch.nn.Identity()
model = model.to(device)
model.eval()

# Apply the preprocessing expected by pretrained ResNet-50
preprocess = weights.transforms()

# Find supported images
extensions = {".jpg", ".jpeg", ".png", ".webp"}
image_files = sorted(
    p for p in IMAGE_DIR.iterdir()
    if p.is_file() and p.suffix.lower() in extensions
)

if not image_files:
    raise SystemExit(
        f"No images found in {IMAGE_DIR}. Check your image files and names."
    )

embeddings = []
image_paths = []

for image_path in image_files:
    try:
        with Image.open(image_path) as image:
            image = image.convert("RGB")
            image_tensor = preprocess(image).unsqueeze(0).to(device)

        with torch.inference_mode():
            vector = model(image_tensor)

        # Normalize vectors so cosine similarity can be calculated easily
        vector = torch.nn.functional.normalize(vector, p=2, dim=1)

        embeddings.append(vector.cpu().numpy()[0])
        image_paths.append(image_path.relative_to(PROJECT_ROOT).as_posix())

        print("Processed:", image_path.name)

    except Exception as error:
        print(f"Skipped {image_path.name}: {error}")

if not embeddings:
    raise SystemExit("No images could be processed successfully.")

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

np.savez_compressed(
    OUTPUT_FILE,
    image_paths=np.array(image_paths),
    embeddings=np.array(embeddings, dtype=np.float32),
)

print("\nEmbedding generation complete!")
print("Images processed:", len(image_paths))
print("Embedding shape:", np.array(embeddings).shape)
print("Saved to:", OUTPUT_FILE)
