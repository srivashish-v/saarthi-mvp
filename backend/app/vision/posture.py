from typing import Any


class PostureAnalyzer:
    """
    Analyzes basic upper-body posture from MediaPipe pose landmarks.

    The goal for V1 is interview posture, not medical or biomechanical analysis.
    """

    # MediaPipe Pose landmark indices
    NOSE = 0
    LEFT_SHOULDER = 11
    RIGHT_SHOULDER = 12

    def analyze(self, pose_result: Any) -> dict:
        if not pose_result or not pose_result.pose_landmarks:
            return {
                "score": 0,
                "status": "No person detected",
                "shoulders_aligned": False,
                "centered": False,
            }

        landmarks = pose_result.pose_landmarks[0]

        nose = landmarks[self.NOSE]
        left_shoulder = landmarks[self.LEFT_SHOULDER]
        right_shoulder = landmarks[self.RIGHT_SHOULDER]

        # Shoulder alignment
        shoulder_difference = abs(
            left_shoulder.y - right_shoulder.y
        )

        shoulders_aligned = shoulder_difference < 0.08

        # Estimate whether the candidate is centered relative
        # to their shoulder line.
        shoulder_center_x = (
            left_shoulder.x + right_shoulder.x
        ) / 2

        center_difference = abs(nose.x - shoulder_center_x)

        centered = center_difference < 0.12

        score = 100

        if not shoulders_aligned:
            score -= 30

        if not centered:
            score -= 25

        score = max(0, score)

        if score >= 85:
            status = "Excellent"
        elif score >= 70:
            status = "Good"
        elif score >= 50:
            status = "Needs Improvement"
        else:
            status = "Poor"

        suggestions = []

        if not shoulders_aligned:
            suggestions.append(
                "Keep your shoulders more level."
            )

        if not centered:
            suggestions.append(
                "Try to sit more centrally in the camera frame."
            )

        if not suggestions:
            suggestions.append(
                "Maintain your current posture."
            )

        return {
            "score": score,
            "status": status,
            "shoulders_aligned": shoulders_aligned,
            "centered": centered,
            "suggestions": suggestions,
        }