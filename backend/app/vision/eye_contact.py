from typing import Any


class EyeContactAnalyzer:
    """
    Estimates camera-facing eye contact using MediaPipe Face Landmarker
    iris and eye landmarks.

    This is an interview-presence metric, not a psychological assessment.
    """

    # MediaPipe Face Landmarker iris landmarks
    LEFT_IRIS = [468, 469, 470, 471, 472]
    RIGHT_IRIS = [473, 474, 475, 476, 477]

    # Eye corner landmarks
    LEFT_EYE_OUTER = 33
    LEFT_EYE_INNER = 133

    RIGHT_EYE_INNER = 362
    RIGHT_EYE_OUTER = 263

    def _center(self, landmarks, indices):
        x = sum(landmarks[i].x for i in indices) / len(indices)
        y = sum(landmarks[i].y for i in indices) / len(indices)

        return x, y

    def _horizontal_position(
        self,
        iris_x: float,
        outer_x: float,
        inner_x: float,
    ) -> float:
        """
        Returns iris position between the two eye corners.

        0.0 = outer side
        1.0 = inner side
        """

        width = inner_x - outer_x

        if abs(width) < 1e-6:
            return 0.5

        return (iris_x - outer_x) / width

    def analyze(self, face_result: Any) -> dict:
        if not face_result or not face_result.face_landmarks:
            return {
                "score": 0,
                "status": "No face detected",
                "looking_at_camera": False,
                "suggestions": [
                    "Keep your face visible to the camera."
                ],
            }

        landmarks = face_result.face_landmarks[0]

        try:
            left_iris_x, left_iris_y = self._center(
                landmarks,
                self.LEFT_IRIS,
            )

            right_iris_x, right_iris_y = self._center(
                landmarks,
                self.RIGHT_IRIS,
            )

            left_position = self._horizontal_position(
                left_iris_x,
                landmarks[self.LEFT_EYE_OUTER].x,
                landmarks[self.LEFT_EYE_INNER].x,
            )

            right_position = self._horizontal_position(
                right_iris_x,
                landmarks[self.RIGHT_EYE_OUTER].x,
                landmarks[self.RIGHT_EYE_INNER].x,
            )

        except (IndexError, AttributeError):
            return {
                "score": 0,
                "status": "Eye landmarks unavailable",
                "looking_at_camera": False,
                "suggestions": [
                    "Make sure your face is clearly visible."
                ],
            }

        # Camera-facing gaze generally places the iris
        # reasonably near the middle region of the eye.
        left_centered = 0.30 <= left_position <= 0.70
        right_centered = 0.30 <= right_position <= 0.70

        looking_at_camera = (
            left_centered and right_centered
        )

        if looking_at_camera:
            score = 90
        elif (
            0.20 <= left_position <= 0.80
            and 0.20 <= right_position <= 0.80
        ):
            score = 70
        else:
            score = 45

        if score >= 85:
            status = "Excellent"
            suggestion = "Maintain your eye contact."
        elif score >= 70:
            status = "Good"
            suggestion = "Try to maintain slightly more consistent eye contact."
        else:
            status = "Needs Improvement"
            suggestion = "Look toward the camera more consistently."

        return {
            "score": score,
            "status": status,
            "looking_at_camera": looking_at_camera,
            "left_iris_position": round(left_position, 3),
            "right_iris_position": round(right_position, 3),
            "suggestions": [suggestion],
        }