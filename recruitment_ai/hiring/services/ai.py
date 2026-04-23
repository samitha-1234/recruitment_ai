# hiring/services/ai.py
from django.conf import settings
import google.generativeai as genai
import math


def get_client():
    """Configure the Google Generative AI client with API key from settings."""
    api_key = getattr(settings, "GOOGLE_API_KEY", None)
    if not api_key:
        print("[ERROR] GOOGLE_API_KEY is missing in settings/.env")
        return None

    genai.configure(api_key=api_key)
    return genai


def _safe_embedding_response(resp):
    """Handle embedding response format safely."""
    if not resp:
        return []

    # Case 1: dict with 'embedding'
    if isinstance(resp, dict) and "embedding" in resp:
        emb = resp["embedding"]
        if isinstance(emb, dict) and "value" in emb:
            return emb["value"]
        if isinstance(emb, list):
            return emb
        return []

    # Case 2: object with attribute
    if hasattr(resp, "embedding"):
        emb = resp.embedding
        if isinstance(emb, dict) and "value" in emb:
            return emb["value"]
        if isinstance(emb, list):
            return emb
        return []

    return []


def cosine_similarity(vec1, vec2):
    """Compute cosine similarity between two vectors."""
    dot = sum(a * b for a, b in zip(vec1, vec2))
    norm1 = math.sqrt(sum(a * a for a in vec1))
    norm2 = math.sqrt(sum(b * b for b in vec2))
    if norm1 == 0 or norm2 == 0:
        return 0.0
    return dot / (norm1 * norm2)


def rank_candidates_for_job(job, candidates):
    """
    Rank candidates for a job using embeddings via Google GenAI.
    Returns a list of (candidate, score) tuples.
    """
    client = get_client()
    if client is None:
        return []

    # ✅ Flexible job description field
    job_desc = (
        getattr(job, "description", None)
        or getattr(job, "job_desc", None)
        or getattr(job, "details", None)
    )

    if not job_desc or not isinstance(job_desc, str) or not job_desc.strip():
        print("[WARN] Job description is empty or invalid.")
        return []

    try:
        job_resp = client.embed_content(
            model=getattr(settings, "EMBEDDING_MODEL", "models/embedding-001"),
            content=job_desc.strip()
        )
        job_embedding = _safe_embedding_response(job_resp)
    except Exception as e:
        print(f"[ERROR] Job embedding failed: {e}")
        return []

    results = []
    for candidate in candidates:
        resume_text = getattr(candidate, "resume_text", None)
        if not resume_text or not isinstance(resume_text, str) or not resume_text.strip():
            print(f"[WARN] Skipping candidate {candidate} (invalid resume)")
            continue

        try:
            cand_resp = client.embed_content(
                model=getattr(settings, "EMBEDDING_MODEL", "models/embedding-001"),
                content=resume_text.strip()
            )
            candidate_embedding = _safe_embedding_response(cand_resp)
        except Exception as e:
            print(f"[ERROR] Embedding failed for candidate {candidate}: {e}")
            continue

        if not candidate_embedding:
            continue

        score = cosine_similarity(job_embedding, candidate_embedding)
        results.append((candidate, score))

    results.sort(key=lambda x: x[1], reverse=True)
    return results


def shortlist(job, candidates, threshold=None):
    """
    Shortlist candidates above a similarity threshold.
    """
    threshold = threshold or float(getattr(settings, "MATCH_THRESHOLD", 0.65))
    ranked = rank_candidates_for_job(job, candidates)
    return [c for c, score in ranked if score >= threshold]


def bias_disparity_ratio(candidates, attribute="gender"):
    """
    Example placeholder: check disparity in selection across groups.
    """
    groups = {}
    for candidate in candidates:
        group = getattr(candidate, attribute, "unknown")
        groups.setdefault(group, 0)
        groups[group] += 1

    if not groups:
        return {}

    max_count = max(groups.values())
    return {g: c / max_count for g, c in groups.items()}
