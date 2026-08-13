import cv2
import mediapipe as mp

from app.vision.engine import SkellyEngine


POSE_CONNECTIONS = [
    (11, 12),  # shoulders
    (11, 13), (13, 15),  # left arm
    (12, 14), (14, 16),  # right arm
    (11, 23), (12, 24),  # torso
    (23, 24),  # hips
    (23, 25), (25, 27),  # left leg
    (24, 26), (26, 28),  # right leg
]


def draw_pose(
    frame,
    pose_result,
    posture,
    head_alignment,
):

    if not pose_result or not pose_result.pose_landmarks:
        return

    landmarks = pose_result.pose_landmarks[0]

    posture_color = get_region_color(
        posture["shoulders_aligned"]
        and posture["centered"]
    )

    head_color = get_region_color(
        head_alignment["aligned"]
    )

    # Body connections
    body_connections = [
        ((11, 12), posture_color),       # shoulders
        ((11, 13), posture_color),
        ((13, 15), posture_color),

        ((12, 14), posture_color),
        ((14, 16), posture_color),

        ((11, 23), posture_color),
        ((12, 24), posture_color),
        ((23, 24), posture_color),

        ((23, 25), posture_color),
        ((25, 27), posture_color),

        ((24, 26), posture_color),
        ((26, 28), posture_color),
    ]

    for (start, end), color in body_connections:

        p1 = landmarks[start]
        p2 = landmarks[end]

        x1 = int(p1.x * frame.shape[1])
        y1 = int(p1.y * frame.shape[0])

        x2 = int(p2.x * frame.shape[1])
        y2 = int(p2.y * frame.shape[0])

        cv2.line(
            frame,
            (x1, y1),
            (x2, y2),
            color,
            4,
        )

    # Head connection
    nose = landmarks[0]
    left_ear = landmarks[7]
    right_ear = landmarks[8]

    nose_x = int(nose.x * frame.shape[1])
    nose_y = int(nose.y * frame.shape[0])

    left_x = int(left_ear.x * frame.shape[1])
    left_y = int(left_ear.y * frame.shape[0])

    right_x = int(right_ear.x * frame.shape[1])
    right_y = int(right_ear.y * frame.shape[0])

    cv2.line(
        frame,
        (left_x, left_y),
        (nose_x, nose_y),
        head_color,
        3,
    )

    cv2.line(
        frame,
        (right_x, right_y),
        (nose_x, nose_y),
        head_color,
        3,
    )

    # Body joints
    important_landmarks = [
        11, 12,
        13, 14,
        15, 16,
        23, 24,
        25, 26,
        27, 28,
    ]

    for index in important_landmarks:

        landmark = landmarks[index]

        x = int(landmark.x * frame.shape[1])
        y = int(landmark.y * frame.shape[0])

        cv2.circle(
            frame,
            (x, y),
            5,
            posture_color,
            -1,
        )

def draw_face(frame, face_result, eye_contact):

    if not face_result or not face_result.face_landmarks:
        return

    landmarks = face_result.face_landmarks[0]

    color = get_region_color(
        eye_contact["looking_at_camera"]
    )

    left_eye = landmarks[468]
    right_eye = landmarks[473]

    for landmark in (left_eye, right_eye):

        x = int(
            landmark.x * frame.shape[1]
        )

        y = int(
            landmark.y * frame.shape[0]
        )

        cv2.circle(
            frame,
            (x, y),
            6,
            color,
            -1,
        )        

def score_color(score):
    if score >= 80:
        return (0, 255, 0)      # Green
    elif score >= 60:
        return (0, 255, 255)    # Yellow
    else:
        return (0, 0, 255)      # Red

def get_region_color(condition):
    if condition:
        return (0, 255, 0)      # GREEN
    return (0, 0, 255)          # RED    
        


def draw_hands(frame, hand_result):
    if not hand_result or not hand_result.hand_landmarks:
        return

    for hand in hand_result.hand_landmarks:
        for landmark in hand:
            x = int(landmark.x * frame.shape[1])
            y = int(landmark.y * frame.shape[0])

            cv2.circle(
                frame,
                (x, y),
                4,
                (0, 255, 0),
                -1,
            )


def main():
    camera = cv2.VideoCapture(0)

    if not camera.isOpened():
        raise RuntimeError("Could not open webcam.")

    engine = SkellyEngine()

    print("Camera started.")
    print("Press SPACE to analyze.")
    print("Press Q to quit.")

    try:
        while True:
            success, frame = camera.read()

            if not success:
                print("Could not read camera frame.")
                break

            cv2.imshow("SKEELY", frame)

            key = cv2.waitKey(1) & 0xFF

            if key == ord("q"):
                break

            if key == 32:
                rgb_frame = cv2.cvtColor(
                    frame,
                    cv2.COLOR_BGR2RGB,
                )

                image = mp.Image(
                    image_format=mp.ImageFormat.SRGB,
                    data=rgb_frame,
                )
                result = engine.analyze(image)
                posture = result["posture"]
                eye_contact = result["eye_contact"]
                head_alignment = result["head_alignment"]
                hand_gesture = result["hand_gesture"]
                score = result["score"]
                tracking = result["tracking"]

                # Run raw MediaPipe detection.
                pose_result = engine.pose_detector.detect(image)
                face_result = engine.face_detector.detect(image)
                hand_result = engine.hand_detector.detect(image)

                # Run SKEELY analysis FIRST
                posture = engine.posture_analyzer.analyze(
                    pose_result
                )

                eye_contact = engine.eye_contact_analyzer.analyze(
                    face_result
                )

                head_alignment = engine.head_alignment_analyzer.analyze(
                    pose_result
                )

                hand_gesture = engine.hand_gesture_analyzer.analyze(
                    hand_result
                )

                # Calculate overall score
                score = engine.scoring_engine.calculate(
                    posture,
                    eye_contact,
                    head_alignment,
                    hand_gesture,
                )

                # NOW draw the visualization
                draw_pose(
                    frame,
                    pose_result,
                    posture,
                    head_alignment,
                )

                draw_face(
                    frame,
                    face_result,
                    eye_contact,
                )

                draw_hands(
                    frame,
                    hand_result,
                )
                print("\n========== SKEELY ==========")

                print(
                    "Pose detected:",
                    len(pose_result.pose_landmarks)
                    if pose_result.pose_landmarks
                    else 0,
                )

                print(
                    "Face detected:",
                    len(face_result.face_landmarks)
                    if face_result.face_landmarks
                    else 0,
                )

                print(
                    "Hands detected:",
                    len(hand_result.hand_landmarks)
                    if hand_result.hand_landmarks
                    else 0,
                )

                print(
                    "Posture:",
                    posture["score"],
                )

                print(
                    "Eye contact:",
                    eye_contact["score"],
                )

                print(
                    "Head:",
                    head_alignment["score"],
                )

                print(
                    "Hands:",
                    hand_gesture["score"],
                )

                print(
                    "OVERALL:",
                    score["overall_score"],
                )

                print("============================\n")

                # Show analyzed frame.
                cv2.imshow("SKEELY Analysis", frame)

    finally:
        engine.close()
        camera.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()