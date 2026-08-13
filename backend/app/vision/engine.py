from pathlib import Path

import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

from app.vision.posture import PostureAnalyzer
from app.vision.eye_contact import EyeContactAnalyzer
from app.vision.head_alignment import HeadAlignmentAnalyzer
from app.vision.hand_gesture import HandGestureAnalyzer
from app.vision.scoring import SkellyScoringEngine


MODEL_DIR = Path(__file__).resolve().parent / "models"


class SkellyEngine:

    def __init__(self):
        self.pose_detector = self._create_pose_detector()
        self.face_detector = self._create_face_detector()
        self.hand_detector = self._create_hand_detector()

        self.posture_analyzer = PostureAnalyzer()
        self.eye_contact_analyzer = EyeContactAnalyzer()
        self.head_alignment_analyzer = HeadAlignmentAnalyzer()
        self.hand_gesture_analyzer = HandGestureAnalyzer()
        self.scoring_engine = SkellyScoringEngine()
        self.history = {
    "posture": [],
    "eye_contact": [],
    "head_alignment": [],
    "hand_gesture": [],
}

        self.max_history = 8

    # --------------------------------------------------
    # MediaPipe detectors
    # --------------------------------------------------

    def _create_pose_detector(self):

        options = vision.PoseLandmarkerOptions(
            base_options=python.BaseOptions(
                model_asset_path=str(
                    MODEL_DIR / "pose_landmarker_full.task"
                )
            ),
            running_mode=vision.RunningMode.IMAGE,
            num_poses=1,
        )

        return vision.PoseLandmarker.create_from_options(
            options
        )

    def _create_face_detector(self):

        options = vision.FaceLandmarkerOptions(
    base_options=python.BaseOptions(
        model_asset_path=str(
            MODEL_DIR / "face_landmarker.task"
        )
    ),
    running_mode=vision.RunningMode.IMAGE,
    num_faces=1,
    min_face_detection_confidence=0.25,
    min_face_presence_confidence=0.25,
)

        return vision.FaceLandmarker.create_from_options(
            options
        )

    def _create_hand_detector(self):

        options = vision.HandLandmarkerOptions(
    base_options=python.BaseOptions(
        model_asset_path=str(
            MODEL_DIR / "hand_landmarker.task"
        )
    ),
    running_mode=vision.RunningMode.IMAGE,
    num_hands=2,
    min_hand_detection_confidence=0.25,
    min_hand_presence_confidence=0.25,
)

        return vision.HandLandmarker.create_from_options(
            options
        )

    def _smooth_score(self, name, score):
        if score is None:
            return None

        history = self.history[name]

        history.append(score)

        if len(history) > self.max_history:
            history.pop(0)

        return round(sum(history) / len(history))

    # --------------------------------------------------
    # Analyze one frame
    # --------------------------------------------------

    def analyze(self, image):

        pose_result = self.pose_detector.detect(image)
        face_result = self.face_detector.detect(image)
        hand_result = self.hand_detector.detect(image)

        posture = self.posture_analyzer.analyze(
            pose_result
        )

        eye_contact = self.eye_contact_analyzer.analyze(
            face_result
        )

        head_alignment = self.head_alignment_analyzer.analyze(
            pose_result
        )

        hand_gesture = self.hand_gesture_analyzer.analyze(
            hand_result
        )

        # -----------------------------------------
        # Temporal smoothing
        # -----------------------------------------

        posture_score = self._smooth_score(
            "posture",
            posture.get("score"),
        )

        eye_score = self._smooth_score(
            "eye_contact",
            eye_contact.get("score"),
        )

        head_score = self._smooth_score(
            "head_alignment",
            head_alignment.get("score"),
        )

        hand_score = self._smooth_score(
            "hand_gesture",
            hand_gesture.get("score"),
        )

        # Keep the original analyzer information,
        # but expose smoothed scores separately.
        posture["smoothed_score"] = posture_score
        eye_contact["smoothed_score"] = eye_score
        head_alignment["smoothed_score"] = head_score
        hand_gesture["smoothed_score"] = hand_score

        # -----------------------------------------
        # Stable scoring
        # -----------------------------------------

        score = self.scoring_engine.calculate(
            posture={
                **posture,
                "score": posture_score,
            },
            eye_contact={
                **eye_contact,
                "score": eye_score,
            },
            head_alignment={
                **head_alignment,
                "score": head_score,
            },
            hand_gesture={
                **hand_gesture,
                "score": hand_score,
            },
        )

        return {
    "pose_result": pose_result,
    "face_result": face_result,
    "hand_result": hand_result,

    "posture": posture,
    "eye_contact": eye_contact,
    "head_alignment": head_alignment,
    "hand_gesture": hand_gesture,

    "score": score,

    "tracking": {
        "pose": bool(pose_result.pose_landmarks),
        "face": bool(face_result.face_landmarks),
        "hands": bool(hand_result.hand_landmarks),
    },
}
    # --------------------------------------------------
    # Cleanup
    # --------------------------------------------------

    def close(self):

        self.pose_detector.close()
        self.face_detector.close()
        self.hand_detector.close()