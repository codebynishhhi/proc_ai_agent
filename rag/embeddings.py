# When a user asks a question, we embed their question the same way, then find the chunks whose vectors are closest.
# all-MiniLM-L6-v2 from HuggingFace — it's small, fast, free, runs locally, and is industry standard for this use case.

import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sentence_transformers import SentenceTransformer
from config import EMBEDDING_MODEL

# Load model once at module level
# This means it loads when the file is imported, not on every function call
print(f"🔄 Loading embedding model: {EMBEDDING_MODEL}")

_model = SentenceTransformer(EMBEDDING_MODEL)
print(f"✅ Embedding model loaded")

def get_embedding(text:str) -> list[float]:
    """
    Convert a single string into a vector.

    Input:  "What is the MSME payment policy?"
    Output: [0.23, -0.41, 0.87, ...] — 384 numbers
    """

    embeddings = _model.encode(text, convert_to_tensor = False)
    print("Embedding list", embeddings.tolist())
    return embeddings.tolist()

def get_embeddings_batch(text : list[str]) -> list[list[float]] :
    """
    Convert a list of strings into a list of vectors.
    Batch processing is faster than calling get_embedding() in a loop.

    Input:  ["chunk 1 text", "chunk 2 text", ...]
    Output: [[0.23, -0.41, ...], [0.11, 0.52, ...], ...]
    """
    embeddings = _model.encode(text, convert_to_tensor=False, show_progress_bar=True)
    return embeddings.tolist()

def get_model():
    """Return the loaded model — used by ChromaDB directly."""
    return _model


if __name__ == "__main__":
    print("\n🧪 Testing embeddings...\n")

    # Test 1 — single embedding via our function
    test_text = "What is the payment policy for MSME vendors?"
    vec = get_embedding(test_text)
    print(f"✅ Single embedding via get_embedding()")
    print(f"   Input:      '{test_text}'")
    print(f"   Dimensions: {len(vec)}")
    print(f"   First 5:    {[round(v, 4) for v in vec[:5]]}")

    # Test 2 — batch via our function
    print("\n🧪 Batch embedding via get_embeddings_batch()")
    sentences = [
        "MSME vendors must be paid within 15 days",
        "Small vendor payment deadline is 15 days",
        "How do we approve emergency purchases?",
    ]
    batch_vecs = get_embeddings_batch(sentences)
    print(f"   Input:  {len(sentences)} sentences")
    print(f"   Output: {len(batch_vecs)} vectors, each {len(batch_vecs[0])} dims")

    # Test 3 — similarity using our vectors
    print("\n🧪 Similarity test using our vectors:")
    from sentence_transformers import util
    import torch

    v1 = torch.tensor(batch_vecs[0])
    v2 = torch.tensor(batch_vecs[1])
    v3 = torch.tensor(batch_vecs[2])

    sim_1_2 = util.cos_sim(v1, v2).item()
    sim_1_3 = util.cos_sim(v1, v3).item()

    print(f"   '{sentences[0]}'")
    print(f"   '{sentences[1]}'")
    print(f"   Similarity (same meaning): {sim_1_2:.4f} ← should be HIGH")
    print(f"\n   '{sentences[0]}'")
    print(f"   '{sentences[2]}'")
    print(f"   Similarity (diff topic):   {sim_1_3:.4f} ← should be LOW")