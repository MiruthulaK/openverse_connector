from sentence_transformers import SentenceTransformer
from PIL import Image

model = SentenceTransformer("clip-ViT-B-32")

def generate_embedding(path):

    img = Image.open(path)

    embedding = model.encode(img)

    return embedding.tolist()