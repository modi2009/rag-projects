from PIL import Image
import numpy as np
from sentence_transformers import SentenceTransformer

class ImageEncoder:
    """
    Encodes images into embeddings using a pretrained CLIP model (CPU-safe).
    """

    def __init__(self, device,model_name="clip-ViT-B-32"):
        print(f"[ImageEncoder] Loading model: {model_name}")
        self.model = SentenceTransformer(model_name)

    def encode(self, images_path: str):
        images = []
        for image_path in images_path:
            images.append(Image.open(image_path).convert("RGB"))
        embeddings = self.model.encode(images, convert_to_numpy=True, normalize_embeddings=True)
            
        return embeddings
