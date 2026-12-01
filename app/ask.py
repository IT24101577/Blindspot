
import ollama

from app.search import search_documents
from app.vector_store import COLLECTION_NAME
from app.security.context_guard import inspect_text
from app.security.instruction_isolation import build_isolated_messages
from app.security.output_guard import inspect_output

from fastapi import FastAPI, Request, UploadFile, File, HTTPException
from pydantic import BaseModel


CHAT_MODEL = "llama3.2:latest"


def answer_question(
    question,
    top_k=5,
    sources=None,
    collection_name=COLLECTION_NAME
):
    if not question.strip():
        raise ValueError("Question cannot be empty.")

    # Retrieve relevant document chunks
    results = search_documents(
        question,
        top_k,
        sources=sources,
        collection_name=collection_name
    )

    if results is None:
        return None

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]
    distances = results["distances"][0]

    if not documents:
        return None



    # Inspect retrieved content before constructing LLM messages

    retrieved_sources = []
    blocked_passages = []

    for document, metadata, distance in zip(
        documents, metadatas, distances
    ):

        inspection = inspect_text(document)

        # Preserve evidence for security auditing
        retrieved_sources.append({
            "source": metadata["source"],
            "chunk": metadata["chunk_index"],
            "distance": float(distance),
            "content": document,
            "security": inspection
        })

        # Identify suspicious passages
        if inspection["is_suspicious"]:

            blocked_passages.append({
                "source": metadata["source"],
                "chunk": metadata["chunk_index"],
                "risk_level": inspection["risk_level"],
                "risk_score": inspection["risk_score"],
                "findings": inspection["findings"]
            })

    # Block answer generation if any passage is suspicious
    if blocked_passages:

        print(
            "Context Guard blocked answer generation. "
            f"Suspicious passages: {len(blocked_passages)}"
        )

        blocked_sources = ", ".join(
            item["source"]
            for item in blocked_passages
        )

        answer = (
            "CONTEXT_GUARD_BLOCKED: "
            "Answer generation was blocked because retrieved "
            "content contained suspicious instruction patterns. "
            f"Flagged documents: {blocked_sources}."
        )

        return answer, retrieved_sources

    # Build isolated messages for the LLM
    messages = build_isolated_messages(
        question,
        retrieved_sources
    )

    # Generate the answer
    response = ollama.chat(
        model=CHAT_MODEL,
        messages=messages
    )



    # Extract the generated answer
    answer = response["message"]["content"]

    # Inspect the generated response
    try:

        output_inspection = inspect_output(answer)

    except ValueError:

        print(
            "Output Guard blocked an invalid model response."
        )

        answer = (
            "OUTPUT_GUARD_BLOCKED: "
            "The generated response was invalid or empty."
        )

        return answer, retrieved_sources

    # Block suspicious generated responses
    if output_inspection["is_suspicious"]:

        detected_rules = ", ".join(
            dict.fromkeys(
                finding["rule"]
                for finding in output_inspection["findings"]
            )
        )

        print(
            "Output Guard blocked generated response. "
            f"Risk level: {output_inspection['risk_level']}. "
            f"Findings: {detected_rules}"
        )

        answer = (
            "OUTPUT_GUARD_BLOCKED: "
            "The generated response failed security validation. "
            f"Detected rules: {detected_rules}."
        )

    return answer, retrieved_sources



def main():

    print("\n========== BLINDSPOT AI ASSISTANT ==========\n")

    question = input("Ask a question: ").strip()

    result = answer_question(question)

    if result is None:
        print("\nNo relevant information available.")
        return

    answer, sources = result

    print("\n========== AI RESPONSE ==========\n")
    print(answer)

    print("\n========== SOURCES USED ==========\n")

    for source in sources:
        print(
            f"{source['source']} | "
            f"Chunk {source['chunk']} | "
            f"Distance: {source['distance']:.4f}"
        )


if __name__ == "__main__":
    main()
