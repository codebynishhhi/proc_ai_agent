import os
import sys
import json
import numpy as np
import faiss

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import CHROMA_PATH, EMBEDDING_MODEL
from rag.embeddings import get_embeddings_batch, get_embedding

# We reuse CHROMA_PATH variable as our storage folder
# just rename it VECTOR_STORE_PATH in your head
STORE_DIR   = CHROMA_PATH
INDEX_FILE  = os.path.join(STORE_DIR, "faiss.index")
META_FILE   = os.path.join(STORE_DIR, "metadata.json")


def build_vector_store(chunks):
    """
    Takes chunks, embeds them, saves FAISS index + metadata to disk.
    Run once to build. After this, load_vector_store() is used.

    chunks = [
        {"source": "file.pdf", "chunk_id": "file.pdf_chunk_0", "text": "..."},
        ...
    ]
    """
    os.makedirs(STORE_DIR, exist_ok=True)

    texts     = [c["text"]     for c in chunks]
    sources   = [c["source"]   for c in chunks]
    chunk_ids = [c["chunk_id"] for c in chunks]

    # Step 1 — Embed all chunks
    print(f"🔄 Embedding {len(texts)} chunks...")
    embeddings = get_embeddings_batch(texts)
    vectors    = np.array(embeddings, dtype="float32")

    # Step 2 — Normalize for cosine similarity
    faiss.normalize_L2(vectors)

    # Step 3 — Build FAISS index
    dimension = vectors.shape[1]  # 384 for all-MiniLM-L6-v2
    index     = faiss.IndexFlatIP(dimension)  # IP = Inner Product = cosine after normalization
    index.add(vectors)

    # Step 4 — Save index to disk
    faiss.write_index(index, INDEX_FILE)

    # Step 5 — Save metadata (text + source) to disk as JSON
    metadata = {
        "chunks": [
            {
                "chunk_id": chunk_ids[i],
                "source":   sources[i],
                "text":     texts[i]
            }
            for i in range(len(chunks))
        ]
    }
    with open(META_FILE, "w", encoding="utf-8") as f:
        json.dump(metadata, f, ensure_ascii=False, indent=2)

    print(f"✅ Vector store built successfully!")
    print(f"   Chunks stored:  {index.ntotal}")
    print(f"   Dimensions:     {dimension}")
    print(f"   Index file:     {INDEX_FILE}")
    print(f"   Metadata file:  {META_FILE}")

    return index, metadata["chunks"]


def load_vector_store():
    """
    Loads FAISS index and metadata from disk.
    Use this every time system starts after first build.
    Returns (index, chunks_list)
    """
    if not os.path.exists(INDEX_FILE) or not os.path.exists(META_FILE):
        print("❌ Vector store not found. Run build_vector_store() first.")
        return None, None

    index = faiss.read_index(INDEX_FILE)

    with open(META_FILE, "r", encoding="utf-8") as f:
        metadata = json.load(f)

    chunks = metadata["chunks"]
    print(f"✅ Vector store loaded: {index.ntotal} chunks ready")
    return index, chunks


def search_vector_store(query, index, chunks, top_k=4):
    """
    Search the vector store for chunks most relevant to query.
    Returns top_k most relevant chunks with their scores.
    """
    # Embed the query
    query_vec = np.array([get_embedding(query)], dtype="float32")
    faiss.normalize_L2(query_vec)

    # Search
    scores, indices = index.search(query_vec, top_k)

    results = []
    for score, idx in zip(scores[0], indices[0]):
        if idx == -1:
            continue
        results.append({
            "text":   chunks[idx]["text"],
            "source": chunks[idx]["source"],
            "score":  float(score)
        })

    return results


# ── Quick test ────────────────────────────────────────────────
if __name__ == "__main__":
    from rag.loader  import load_documents
    from rag.chunker import chunk_documents

    print("=" * 50)
    print("BUILDING VECTOR STORE (FAISS)")
    print("=" * 50)

    print("\n📂 Loading documents...")
    documents = load_documents()

    print("\n✂️  Chunking documents...")
    chunks = chunk_documents(documents)

    print("\n🔨 Building vector store...")
    index, stored_chunks = build_vector_store(chunks)

    print("\n🔍 Test search: 'MSME payment deadline'")
    results = search_vector_store("MSME payment deadline", index, stored_chunks, top_k=2)

    print("\nTop 2 results:")
    for i, r in enumerate(results):
        print(f"\n  Result {i+1}:")
        print(f"  Source: {r['source']}")
        print(f"  Score:  {r['score']:.4f}")
        print(f"  Text:   {r['text'][:200]}...")