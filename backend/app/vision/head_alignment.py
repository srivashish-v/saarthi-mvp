from typing import Any


class HeadAlignmentAnalyzer:
    """
    Estimates whether the candidate's head is reasonably aligned
    with the camera for an interview.
    """

    NOSE = 0
    LEFT_EAR = 7
    RIGHT_EAR = 8

    def analyze(self, pose_result: Any) -> dict:
        if not pose_result or not pose_result.pose_landmarks:
            return {
                "score": 0,
                "status": "No person detected",
                "aligned": False,
            }

        landmarks = pose_result.pose_landmarks[0]

        nose = landmarks[self.NOSE]
        left_ear = landmarks[self.LEFT_EAR]
        right_ear = landmarks[self.RIGHT_EAR]

        ear_center_x = (
            left_ear.x + right_ear.x
        ) / 2

        horizontal_offset = abs(
            nose.x - ear_center_x
        )

        aligned = horizontal_offset < 0.10

        score = 100 if aligned else 65

        if score >= 85:
            status = "Excellent"
        elif score >= 70:
            status = "Good"
        else:
            status = "Needs Improvement"

        suggestions = []

        if not aligned:
            suggestions.append(
                "Keep your head more naturally aligned with the camera."
            )
        else:
            suggestions.append(
                "Good head alignment."
            )

        return {
            "score": score,
            "status": status,
            "aligned": aligned,
            "suggestions": suggestions,
        }