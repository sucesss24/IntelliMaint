
import random


class SensorSimulator:

    @staticmethod
    def generate_reading(
        mode: str = "normal",
        sequence: int = 0,
        base_runtime_hours: float = 2500.0
    ) -> dict:

        if mode not in ("normal", "degrading"):
            raise ValueError(
                "Mode must be 'normal' or 'degrading'"
            )

        if sequence < 0:
            raise ValueError("Sequence cannot be negative")

        if base_runtime_hours < 0:
            raise ValueError("Runtime hours cannot be negative")

        # Gradually increase degradation over successive readings
        degradation = (
            min(sequence * 0.08, 1.0)
            if mode == "degrading"
            else 0.0
        )

        temperature = (
            65 + degradation * 25
            + random.uniform(-2, 2)
        )

        vibration = (
            2.5 + degradation * 5
            + random.uniform(-0.3, 0.3)
        )

        pressure = (
            110 - degradation * 12
            + random.uniform(-2, 2)
        )

        power = (
            9 + degradation * 6
            + random.uniform(-0.5, 0.5)
        )

        runtime_hours = base_runtime_hours + sequence

        return {
            "temperature": round(max(0, temperature), 2),
            "vibration": round(max(0, vibration), 2),
            "pressure": round(max(0, pressure), 2),
            "power": round(max(0, power), 2),
            "runtime_hours": round(runtime_hours, 2)
        }
