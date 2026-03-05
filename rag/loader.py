# This file's only job: read PDFs and TXT files from your data/ folder and return raw text per document

import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from pypdf import PdfReader
from config import DOCS_PATH

def load_documents():
    """
    Reads all PDFs and TXT files from the data/ folder.
    Returns a list of dicts:
    [
        {"source": "procurement_policy.pdf", "text": "full text here..."},
        {"source": "payment_terms.txt",      "text": "full text here..."},
        ...
    ]
    """

    documents = []

    if not os.path.exists(DOCS_PATH):
        print(f"Folder not found : {DOC_PATH}")
        return documents

    for filename in os.listdir(DOCS_PATH):
        filepath = os.path.join(DOCS_PATH, filename)

        # load pdf 
        if filename.endswith(".pdf"):
            try:
                reader = PdfReader(filepath)
                text = ""
                for page in reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text = text + page_text + "\n"

                if text.strip():
                    documents.append({
                        "source": filename,
                        "text":text.strip()
                    })

                    print(f"Loaded pdf {filename} having ({len(text)}) characters!")
                else:
                    print(f"Empty pdf {filename}")

            except Exception as e:
                print(f"Failed to load document - {filename} : {e}") 

        # load txt
        elif filename.endswith(".txt"):
            try:
                with open(filepath, "r", encoding="utf-8") as f:
                    text = f.read()

                if text.strip():
                    documents.append({
                        "source":filename,
                        "text": text.strip()
                    })

                    print(f"Loaded pdf {filename} having ({len(text)}) characters!")
                else:
                    print(f"Empty pdf {filename}")
            except Exception as e:
                print(f"failed to load the {filename} :{e}")

    print(f"Total documents loader are ({len(documents)})")
    return documents
        


# ── Quick test ────────────────────────────────────────────────
if __name__ == "__main__":
    docs = load_documents()
    print("\nSample from first document:")
    if docs:
        print(f"Source: {docs[0]['source']}")
        print(f"First 300 chars:\n{docs[0]['text'][:300]}")