from sentence_transformers import SentenceTransformer

class TextEncoder:
    """
    Encodes text (metadata or captions) into vector embeddings.
    """

    def __init__(self, device, model_name="clip-ViT-B-32"):
        print(f"[TextEncoder] Loading model: {model_name}")
        self.model = SentenceTransformer(model_name)

    def encode(self, text: str):
        embedding = self.model.encode(text, convert_to_numpy=True, normalize_embeddings=True)
        return embedding
