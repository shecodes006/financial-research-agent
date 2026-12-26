import sys
import time
from pathlib import Path

import pdfplumber

from common import collection, embed

SIZE, OVERLAP, BATCH = 2500, 300, 20


def chunks(path):
    name = Path(path).stem
    with pdfplumber.open(path) as pdf:
        for page_no, page in enumerate(pdf.pages, start=1):
            text = page.extract_text() or ""
            for start in range(0, len(text), SIZE - OVERLAP):
                piece = text[start:start + SIZE].strip()
                if piece:
                    yield f"{name}-p{page_no}-{start}", piece, {"report": name, "page": page_no}


if len(sys.argv) != 2:
    sys.exit("Usage: python ingest.py report.pdf")

all_chunks = list(chunks(sys.argv[1]))
done = set(collection.get(include=[])["ids"])
todo = [c for c in all_chunks if c[0] not in done]
print(f"{len(all_chunks)} chunks, {len(todo)} still to embed")

for i in range(0, len(todo), BATCH):
    ids, docs, metas = map(list, zip(*todo[i:i + BATCH]))
    vectors = embed(docs, "RETRIEVAL_DOCUMENT")
    collection.add(ids=ids, documents=docs, metadatas=metas, embeddings=vectors)
    time.sleep(30)
    print(f"Saved {min(i + BATCH, len(todo))}/{len(todo)}")
