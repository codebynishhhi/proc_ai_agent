import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import CHUNK_SIZE, CHUNK_OVERLAP


def chunk_documents(documents):
    """
    Takes list of documents from loader.py:
    [{"source": "file.pdf", "text": "full text..."}]

    Returns list of chunks:
    [{"source": "file.pdf", "chunk_id": "file.pdf_0", "text": "chunk text..."}]
    """

    all_chunks = []

    for doc in documents:
        source = doc["source"]
        text = doc["text"]

        chunks = split_text(text, CHUNK_SIZE, CHUNK_OVERLAP)

        for i, chunked_text in enumerate(chunks):
            all_chunks.append({
                "source" : source,
                "text" : chunked_text, 
                "chunk_id": f"{source}_chunk_{i}",
            })

        print(f"📄 {source} → {len(chunks)} chunks")

    print(f"\n✅ Total chunks created: {len(all_chunks)}")
    return all_chunks


def split_text(text, chunk_size, chunk_overlap):
    """
    Splits a long string into overlapping chunks.

    Mental model:
    - Start at position 0
    - Take chunk_size characters
    - Move forward by (chunk_size - chunk_overlap)
    - Repeat until end of text
    """
    chunks = []
    start  = 0

    while start < len(text):
        end = start + chunk_size
        chunk_text = text[start:end].strip()

        if chunk_text:
            chunks.append(chunk_text)

        # Move forward, but step back by overlap amount
        # so next chunk has context from end of this chunk
        start += chunk_size - chunk_overlap

    return chunks


# ── Quick test ────────────────────────────────────────────────
if __name__ == "__main__":
    # Import loader to get real documents
    import sys
    sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from rag.loader import load_documents

    print("Loading documents...")
    documents = load_documents()

    print("\nChunking documents...")
    chunks = chunk_documents(documents)

    print(f"\nSample chunk:")
    print(f"  source:   {chunks[0]['source']}")
    print(f"  chunk_id: {chunks[0]['chunk_id']}")
    print(f"  length:   {len(chunks[0]['text'])} chars")
    print(f"  preview:  {chunks[0]['text'][:200]}")
