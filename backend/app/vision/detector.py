from pathlib import Path

from mediapipe.tasks import python
from mediapipe.tasks.python import vision


BASE_DIR = Path(__file__).resolve().parent
MODEL_DIR = BASE_DIR / "models"


POSE_MODEL = MODEL_DIR / "pose_landmarker_full.task"
FACE_MODEL = MODEL_DIR / "face_landmarker.task"
HAND_MODEL = MODEL_DIR / "hand_landmarker.task"


class SkellyDetector:
    def __init__(self):
        self.pose = self._create_pose()
        self.face = self._create_face()
        self.hand = self._create_hand()

    def _create_pose(self):
        options = vision.PoseLandmarkerOptions(
            base_options=python.BaseOptions(
                model_asset_path=str(POSE_MODEL)
            ),
            running_mode=vision.RunningMode.IMAGE,
            num_poses=1,
        )

        return vision.PoseLandmarker.create_from_options(options)

    def _create_face(self):
        options = vision.FaceLandmarkerOptions(
            base_options=python.BaseOptions(
                model_asset_path=str(FACE_MODEL)
            ),
            running_mode=vision.RunningMode.IMAGE,
            num_faces=1,
        )

        return vision.FaceLandmarker.create_from_options(options)

    def _create_hand(self):
        options = vision.HandLandmarkerOptions(
            base_options=python.BaseOptions(
                model_asset_path=str(HAND_MODEL)
            ),
            running_mode=vision.RunningMode.IMAGE,
            num_hands=2,
        )

        return vision.HandLandmarker.create_from_options(options)

    def close(self):
        self.pose.close()
        self.face.close()
        self.hand.close()