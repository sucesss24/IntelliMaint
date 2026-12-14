
import os
import traceback
from pathlib import Path

from dotenv import load_dotenv
from google import genai


# Load backend environment variables.
BACKEND_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BACKEND_DIR / ".env")


class MaintenanceRecommendationService:

    def __init__(self):
        self.client = None
        self.model = "gemini-3.8-flash"

        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            print("GEMINI STATUS: API key not found.", flush=True)
            return

        try:
            self.client = genai.Client(api_key=api_key)
            print("GEMINI STATUS: Client initialized.", flush=True)

        except Exception as exc:
            print(
                f"GEMINI CLIENT INITIALIZATION FAILED: {type(exc).__name__}: {exc}",
                flush=True,
            )

    def generate_recommendation(
        self,
        readings: dict,
        prediction: dict,
        asset_name: str = "Industrial Asset",
    ) -> str:

        if self.client is not None:
            try:
                recommendation = self._generate_with_gemini(
                    readings,
                    prediction,
                    asset_name,
                )

                print("GEMINI STATUS: AI recommendation generated.", flush=True)
                return recommendation

            except Exception as exc:
                print(
                    f"GEMINI API GENERATION FAILED: {type(exc).__name__}: {exc}",
                    flush=True,
                )
                traceback.print_exc()

        print("GEMINI STATUS: Using local fallback.", flush=True)

        return self._generate_fallback(
            readings,
            prediction,
            asset_name,
        )

    def _generate_with_gemini(
        self,
        readings: dict,
        prediction: dict,
        asset_name: str,
    ) -> str:

        explanation = prediction.get("prediction_explanation", [])

        explanation_text = "\n".join(
            [
                (
                    f"- {item.get('sensor', 'Unknown sensor')}: "
                    f"reading={item.get('reading', 'Unavailable')}, "
                    f"effect={item.get('effect', 'Unavailable')}, "
                    f"contribution={item.get('contribution', 'Unavailable')}"
                )
                for item in explanation
            ]
        )

        prompt = f"""
You are an industrial equipment maintenance assistant.

Analyze the following asset health information.

Asset: {asset_name}

Sensor readings:
{readings}

Prediction:
- Health score: {prediction.get('health_score')}
- Failure probability: {prediction.get('failure_probability')}
- Risk level: {prediction.get('risk_level')}
- Remaining useful life: {prediction.get('remaining_useful_life_days')} days

Model explanation:
{explanation_text}

Generate a practical maintenance recommendation.

Requirements:
1. Explain the main sensor readings contributing to the risk.
2. Suggest specific inspection and maintenance actions.
3. Mention what should be monitored.
4. Prioritize actions according to the risk level.
5. Use simple professional English.
6. Keep the response between 100 and 150 words.
7. Do not invent sensor readings or claim that failure is certain.
8. Do not recommend unsafe maintenance procedures.
9. Recommend qualified technician inspection where appropriate.

Return only the maintenance recommendation.
"""

        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
        )

        recommendation = (response.text or "").strip()

        if not recommendation:
            raise RuntimeError(
                "Gemini returned an empty maintenance recommendation"
            )

        return recommendation

    def _generate_fallback(
        self,
        readings: dict,
        prediction: dict,
        asset_name: str,
    ) -> str:

        risk = str(
            prediction.get("risk_level", "Low")
        ).lower()

        health = prediction.get("health_score", "Unavailable")
        probability = prediction.get(
            "failure_probability",
            "Unavailable",
        )

        temperature = readings.get("temperature", "Unavailable")
        vibration = readings.get("vibration", "Unavailable")
        pressure = readings.get("pressure", "Unavailable")
        power = readings.get("power", "Unavailable")
        runtime = readings.get("runtime_hours", "Unavailable")

        explanation = prediction.get(
            "prediction_explanation", []
        )

        main_factors = []

        for item in explanation[:3]:
            sensor = item.get("sensor")
            reading = item.get("reading")

            if sensor:
                main_factors.append(
                    f"{sensor} (reading: {reading})"
                )

        factor_text = (
            ", ".join(main_factors)
            if main_factors
            else "the available sensor readings"
        )

        if risk == "high":
            priority = (
                "Arrange prompt inspection by a qualified maintenance "
                "technician. Assess whether the equipment should be "
                "safely stopped according to site procedures."
            )
        elif risk == "medium":
            priority = (
                "Schedule a maintenance inspection soon and investigate "
                "the readings contributing to the predicted risk."
            )
        else:
            priority = (
                "Continue routine preventive maintenance and monitor "
                "the equipment for unusual changes."
            )

        return (
            f"Maintenance recommendation for {asset_name}: "
            f"The predicted risk level is {risk.upper()}, with a "
            f"health score of {health} and failure probability of "
            f"{probability}. The main model explanation factors are "
            f"{factor_text}. Current recorded readings are temperature "
            f"{temperature}, vibration {vibration}, pressure {pressure}, "
            f"power {power}, and runtime {runtime} hours. "
            f"{priority} Compare future readings with the equipment's "
            f"normal operating range and review changes in temperature, "
            f"vibration, pressure, and power consumption. Record inspection "
            f"findings and maintenance actions in the equipment history. "
            f"This is a model-based recommendation, not confirmation "
            f"that equipment failure will occur."
        )
