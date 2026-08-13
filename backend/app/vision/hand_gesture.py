from typing import Any


class HandGestureAnalyzer:
    """
    Analyzes hand visibility and movement for interview presence.

    This does not attempt to identify specific gestures.
    It measures whether hand movement appears natural or excessive.
    """

    def __init__(self):
        self.previous_positions: list[tuple[float, float]] = []

    def _hand_center(self, hand_landmarks):
        xs = [landmark.x for landmark in hand_landmarks]
        ys = [landmark.y for landmark in hand_landmarks]

        return (
            sum(xs) / len(xs),
            sum(ys) / len(ys),
        )

    def analyze(self, hand_result: Any) -> dict:
        if not hand_result or not hand_result.hand_landmarks:
            self.previous_positions = []

            return {
                "score": None,
                "status": "Hands not visible",
                "hands_detected": 0,
                "movement": "none",
                "suggestions": [
                    "Keep natural hand gestures within the camera frame."
                ],
            }

        centers = [
            self._hand_center(hand)
            for hand in hand_result.hand_landmarks
        ]

        movement = 0.0

        if self.previous_positions:
            distances = []

            for current, previous in zip(
                centers,
                self.previous_positions,
            ):
                dx = current[0] - previous[0]
                dy = current[1] - previous[1]

                distance = (dx * dx + dy * dy) ** 0.5
                distances.append(distance)

            if distances:
                movement = sum(distances) / len(distances)

        self.previous_positions = centers

        # These thresholds are intentionally conservative for V1.
        if movement < 0.015:
            movement_status = "low"
            score = 75
        elif movement < 0.06:
            movement_status = "moderate"
            score = 90
        else:
            movement_status = "high"
            score = 55

        if movement_status == "high":
            suggestion = "Try to keep hand movements more controlled."
        elif movement_status == "low":
            suggestion = "Natural hand gestures can help make your communication engaging."
        else:
            suggestion = "Your hand movement appears natural."

        return {
            "score": score,
            "status": "Good" if score >= 70 else "Needs Improvement",
            "hands_detected": len(centers),
            "movement": movement_status,
            "movement_value": round(movement, 4),
            "suggestions": [suggestion],
        }

    def reset(self):
        self.previous_positions = []