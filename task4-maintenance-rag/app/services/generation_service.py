
import json

import ollama

from app.core.config import settings
from app.retrieval.retrieval_service import retrieval_service


ABSTENTION_MESSAGE = (
    "I don't have enough information in the maintenance manuals "
    "to answer this question reliably."
)


class GenerationServiceError(Exception):
    """Raised when grounded answer generation fails."""


class GenerationService:

    def __init__(self):
        self.client = ollama.Client(host=settings.OLLAMA_HOST)
        self.model = settings.OLLAMA_CHAT_MODEL

    def generate_answer(self, question: str) -> dict:
        """Generate an answer grounded in retrieved maintenance documents."""

        if not question or not question.strip():
            raise ValueError("Question must not be empty.")

        retrieval = retrieval_service.retrieve(question)

        retrieved_chunks = retrieval["results"]

        # Never call the LLM when retrieval finds no relevant evidence.
        if not retrieved_chunks:
            return {
                "question": question,
                "answer": ABSTENTION_MESSAGE,
                "is_grounded": False,
                "sources": [],
                "retrieved_chunks": [],
            }

        context_parts = []

        for index, chunk in enumerate(retrieved_chunks, start=1):
            context_parts.append(
                f"""
DOCUMENT {index}
Source: {chunk['source']}
Section: {chunk['section']}
Chunk ID: {chunk['chunk_id']}
Content:
{chunk['content']}
"""
            )

        context = "\n\n".join(context_parts)

        system_prompt = """
You are OpsFlo, an industrial maintenance knowledge assistant.

Your task is to answer questions using ONLY the maintenance document
context provided by the user.

STRICT RULES:

1. Do not use outside knowledge or assumptions.
2. Do not invent maintenance procedures, causes, measurements,
   specifications, or safety instructions.
3. If the context does not contain enough information to answer,
   set insufficient_information to true.
4. Every factual answer must be supported by the provided context.
5. Cite the exact source filename and section from the context.
6. Never invent a source or section.
7. If the question is unrelated to industrial maintenance,
   set insufficient_information to true.
8. Keep the answer clear, practical, and concise.

Return ONLY valid JSON with this structure:

{
  "answer": "Your answer here",
  "insufficient_information": false,
  "citations": [
    {
      "source": "exact-filename.md",
      "section": "Exact section heading"
    }
  ]
}

If there is insufficient information, return:

{
  "answer": "I don't have enough information in the maintenance manuals to answer this question reliably.",
  "insufficient_information": true,
  "citations": []
}
"""

        user_prompt = f"""
QUESTION:
{question}

RETRIEVED MAINTENANCE DOCUMENTS:
{context}

Answer the question using only the retrieved documents.
Return the required JSON structure.
"""

        try:
            response = self.client.chat(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": system_prompt,
                    },
                    {
                        "role": "user",
                        "content": user_prompt,
                    },
                ],
                format="json",
                options={
                    "temperature": 0,
                },
            )

            response_content = response["message"]["content"]
            generated_data = json.loads(response_content)

            answer = generated_data.get("answer")
            citations = generated_data.get("citations", [])
            insufficient_information = generated_data.get(
                "insufficient_information",
                True,
            )

            if not isinstance(answer, str) or not answer.strip():
                raise GenerationServiceError(
                    "The LLM returned an empty answer."
                )

            if insufficient_information:
                return {
                    "question": question,
                    "answer": ABSTENTION_MESSAGE,
                    "is_grounded": False,
                    "sources": [],
                    "retrieved_chunks": retrieved_chunks,
                }

            if not isinstance(citations, list) or not citations:
                raise GenerationServiceError(
                    "The LLM did not provide valid source citations."
                )

            # Only accept citations that exist in retrieved evidence.
            allowed_sources = {
                (chunk["source"], chunk["section"])
                for chunk in retrieved_chunks
            }

            validated_sources = []

            for citation in citations:
                if not isinstance(citation, dict):
                    continue

                source = citation.get("source")
                section = citation.get("section")

                if (source, section) in allowed_sources:
                    validated_sources.append(
                        {
                            "source": source,
                            "section": section,
                        }
                    )

            # Reject answers whose citations cannot be verified.
            if not validated_sources:
                raise GenerationServiceError(
                    "The generated answer contains no verifiable citations."
                )

            # Remove duplicate citations while preserving order.
            unique_sources = []
            seen_sources = set()

            for source in validated_sources:
                key = (source["source"], source["section"])

                if key not in seen_sources:
                    seen_sources.add(key)
                    unique_sources.append(source)

            return {
                "question": question,
                "answer": answer.strip(),
                "is_grounded": True,
                "sources": unique_sources,
                "retrieved_chunks": retrieved_chunks,
            }

        except GenerationServiceError:
            raise

        except Exception as exc:
            raise GenerationServiceError(
                f"Unable to generate a grounded answer: {exc}"
            ) from exc


generation_service = GenerationService()
