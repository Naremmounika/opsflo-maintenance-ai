
import json

from google import genai
from google.genai import types

from app.core.config import settings
from app.retrieval.retrieval_service import retrieval_service


ABSTENTION_MESSAGE = (
    "I don't have enough information in the maintenance manuals "
    "to answer this question reliably."
)


class GenerationServiceError(Exception):
    """Raised when grounded answer generation fails."""


SYSTEM_PROMPT = """
You are OpsFlo, an industrial maintenance knowledge assistant.

Answer questions using ONLY the maintenance document context provided.

STRICT RULES:

1. Do not use outside knowledge or assumptions.
2. Do not invent maintenance procedures, causes, measurements,
   specifications, or safety instructions.
3. If context does not contain enough information, set
   insufficient_information to true.
4. Every factual answer must be supported by the provided context.
5. Cite the exact source filename and section from the context.
6. Never invent a source or section.
7. If the question is unrelated to industrial maintenance,
   set insufficient_information to true.
8. Keep answers clear, practical, and concise.

Return valid JSON with this structure:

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

If information is insufficient, return:

{
  "answer": "I don't have enough information in the maintenance manuals to answer this question reliably.",
  "insufficient_information": true,
  "citations": []
}
"""


class GenerationService:

    def __init__(self):
        self.client = None
        self.model = settings.GEMINI_CHAT_MODEL

    def _get_client(self):
        if not settings.GEMINI_API_KEY:
            raise GenerationServiceError(
                "Gemini API key is not configured."
            )

        if self.client is None:
            self.client = genai.Client(
                api_key=settings.GEMINI_API_KEY
            )

        return self.client

    def generate_answer(self, question: str) -> dict:
        """Generate an answer grounded in retrieved documents."""

        if not question or not question.strip():
            raise ValueError("Question must not be empty.")

        retrieval = retrieval_service.retrieve(question)
        retrieved_chunks = retrieval["results"]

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

        user_prompt = f"""
QUESTION:
{question}

RETRIEVED MAINTENANCE DOCUMENTS:
{context}

Answer using only the retrieved documents.
Return the required JSON structure.
"""

        try:
            response = self._get_client().models.generate_content(
                model=self.model,
                contents=user_prompt,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_PROMPT,
                    temperature=0,
                    response_mime_type="application/json",
                ),
            )

            response_content = response.text

            if not response_content:
                raise GenerationServiceError(
                    "The LLM returned an empty response."
                )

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
                    validated_sources.append({
                        "source": source,
                        "section": section,
                    })

            if not validated_sources:
                raise GenerationServiceError(
                    "The generated answer contains no verifiable citations."
                )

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
