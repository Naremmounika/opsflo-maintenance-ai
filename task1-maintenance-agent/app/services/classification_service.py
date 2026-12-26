
from google import genai
from google.genai import types
from google.genai.errors import APIError
from pydantic import ValidationError

from app.core.config import settings
from app.schemas.complaint import ComplaintClassification


class ClassificationError(Exception):
    """Raised when a complaint cannot be classified."""


SYSTEM_PROMPT = """
You are an intelligent industrial maintenance complaint
classification assistant.

Analyze the maintenance complaint and classify it.

You must identify:

1. category:
   - Electrical: Electrical systems, wiring, motors,
     power supply, circuits, electrical faults.
   - Mechanical: Motors, pumps, bearings, vibration,
     leakage, mechanical wear, physical damage.
   - Sensor: Sensors, instrumentation, measurement,
     calibration, sensor communication failures.
   - Unknown: Insufficient information or complaints
     that do not clearly belong to the above categories.

2. priority:
   - High: Immediate safety risk, smoke, fire, electrical
     hazards, severe equipment failure, or production-critical
     breakdown.
   - Medium: Equipment malfunction that requires timely
     attention but has no clearly stated immediate danger.
   - Low: Minor issues, routine maintenance, or non-urgent
     observations.

3. reasoning:
   - Briefly explain the classification.
   - Do not invent facts not present in the complaint.

Important rules:
- Return only information supported by the complaint.
- If the equipment category is unclear, choose Unknown.
- If urgency is unclear, use Medium rather than assuming
  an emergency.
- Never ignore a clearly described safety risk.
- Do not provide repair instructions.
- Follow the exact JSON schema provided.
"""


class MaintenanceClassificationService:

    def __init__(self):
        self.client = None
        self.model = settings.GEMINI_MODEL

    def classify(
        self,
        description: str,
    ) -> ComplaintClassification:

        try:
            if not settings.GEMINI_API_KEY:
                raise ClassificationError(
                    "Gemini API key is not configured."
                )

            if self.client is None:
                self.client = genai.Client(
                    api_key=settings.GEMINI_API_KEY
                )

            response = self.client.models.generate_content(
                model=self.model,
                contents=(
                    f"{SYSTEM_PROMPT}\n\n"
                    "Classify this maintenance complaint:\n\n"
                    f"{description}"
                ),
                config=types.GenerateContentConfig(
                    temperature=0,
                    response_mime_type="application/json",
                    response_json_schema=(
                        ComplaintClassification.model_json_schema()
                    ),
                ),
            )

            response_content = response.text

            if not response_content:
                raise ClassificationError(
                    "The AI model returned an empty response."
                )

            return ComplaintClassification.model_validate_json(
                response_content
            )

        except APIError as exc:
            raise ClassificationError(
                f"Gemini API error: {exc}"
            ) from exc

        except ValidationError as exc:
            raise ClassificationError(
                "The AI returned an invalid classification."
            ) from exc

        except ClassificationError:
            raise

        except Exception as exc:
            raise ClassificationError(
                "Unable to classify the maintenance complaint."
            ) from exc


classification_service = MaintenanceClassificationService()
