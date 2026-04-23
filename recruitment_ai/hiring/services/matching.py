import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from .ai import embed_text
from ..models import TextEmbedding


def get_or_create_embedding(obj_type: str, obj_id: int, text: str):
    try:
        te = TextEmbedding.objects.get(object_type=obj_type, object_id=obj_id)
        return np.array(te.vector, dtype=float)
    except TextEmbedding.DoesNotExist:
        vec = embed_text(text)
        TextEmbedding.objects.create(object_type=obj_type, object_id=obj_id, vector=vec)
        return np.array(vec, dtype=float)


def similarity(vec_a, vec_b) -> float:
    if vec_a.size == 0 or vec_b.size == 0:
        return 0.0
    a = vec_a.reshape(1, -1)
    b = vec_b.reshape(1, -1)
    return float(cosine_similarity(a, b)[0][0])