import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from rag.vector_store import load_vector_store, search_vector_store
from config import TOP_K_RESULTS

# ── Module-level cache ────────────────────────────────────────
# Load once when module is imported, reuse forever
# Avoids reloading FAISS index on every query (slow)
_index  = None
_chunks = None

def ensure_loaded():
    """
    Lazy loader - Loads the vector store on the first all,
    returns cached version on subsequent calls. 
    """
    global _index, _chunks
    if _index is None or _chunks is None:
        _index, _chunks = load_vector_store()
    return _index, _chunks

def retrieve(query :str, top_k :int = TOP_K_RESULTS) -> str :
    """
    Main function — takes a question, returns formatted context string.\

    Input:  "What is the payment deadline for MSME vendors?"
    Output: Formatted string with top relevant chunks ready for LLM prompt
    """

    index, chunks = ensure_loaded()

    if index is None:
        return f"Vector store not available. Build it first!"

    # Search for relevant chunks
    results = search_vector_store(query, index, chunks, top_k=top_k)

    if not results:
        return "No relevant policy information found for this query."

    # format the content /results into clean string for LLM
    context_parts = []
    for i, results in enumerate(results):
        context_parts.append({
            f"[Source {i+1}: {result['source']} | Relevance: {result['score']:.2f}]\n"
            f"{result['text']}"
        })

    context = "\n\n---\n\n".join(context_parts)
    return context


def retrieve_with_sources(query: str, top_k: int = TOP_K_RESULTS) -> dict:
    """
    Same as retrieve() but returns structured dict instead of string.
    Useful when you need source info separately from text.

    Returns:
    {
        "context": "formatted string for LLM",
        "sources": ["payment_terms.pdf", "procurement_policy.txt"],
        "chunks":  [{"text": "...", "source": "...", "score": 0.74}, ...]
    }
    """
    index, chunks = ensure_loaded()

    if index is None:
        return {"context": "Vector store not available.", "sources": [], "chunks": []}

    results = search_vector_store(query, index, chunks, top_k=top_k)

    context_parts = []
    sources       = []

    for i, result in enumerate(results):
        context_parts.append(
            f"[Source {i+1}: {result['source']} | Relevance: {result['score']:.2f}]\n"
            f"{result['text']}"
        )
        if result["source"] not in sources:
            sources.append(result["source"])

    return {
        "context": "\n\n---\n\n".join(context_parts),
        "sources": sources,
        "chunks":  results
    }


# ── Quick test ────────────────────────────────────────────────
if __name__ == "__main__":

    test_queries = [
        "What is the payment deadline for MSME vendors?",
        "Who approves emergency purchases above 1 lakh?",
        "What documents does a new vendor need to submit?",
        "What happens if an invoice fails three way matching?",
        "How far in advance must contract renewal be initiated?",
    ]

    print("=" * 60)
    print("RETRIEVER TEST — 5 QUERIES")
    print("=" * 60)

    for i, query in enumerate(test_queries):
        print(f"\n{'─'*60}")
        print(f"Query {i+1}: {query}")
        print(f"{'─'*60}")

        result = retrieve_with_sources(query, top_k=2)

        print(f"Sources found: {result['sources']}")
        print(f"\nTop chunk preview:")
        if result["chunks"]:
            top = result["chunks"][0]
            print(f"  Source: {top['source']}")
            print(f"  Score:  {top['score']:.4f}")
            print(f"  Text:   {top['text'][:250]}...")