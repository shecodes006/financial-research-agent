"""Ask questions about the ingested report:  python ask.py"""
from common import LLM_MODEL, client, collection, embed, with_retry

PROMPT = """Answer the question using only the excerpts below.
Cite the page after each fact, like [p. 12].
Quote figures with their units and financial year.
If the excerpts do not contain the answer, say you could not find it.
If figures for the same item differ, explain what each one measures, using the excerpts.

Excerpts:
{context}

Question: {question}"""


def answer(question):
    hits = collection.query(query_embeddings=embed([question], "RETRIEVAL_QUERY"), n_results=6)
    context = "\n\n".join(
        f"[{m['report']}, p. {m['page']}]\n{d}"
        for d, m in zip(hits["documents"][0], hits["metadatas"][0])
    )
    response = with_retry(lambda: client.models.generate_content(
        model=LLM_MODEL, contents=PROMPT.format(context=context, question=question)
    ))
    return response.text


if collection.count() == 0:
    raise SystemExit("Nothing ingested yet. Run: python ingest.py report.pdf")

while question := input("\nQuestion (Enter to quit): ").strip():
    print(answer(question))
