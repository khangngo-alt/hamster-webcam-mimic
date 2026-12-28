"""Watches your face and hands, and shows a hamster doing the same thing."""

import time
from pathlib import Path

import cv2
import mediapipe as mp
from mediapipe.tasks import python as mp_tasks
from mediapipe.tasks.python import vision

from expressions import choose_face, fingertip_gap, head_tilt, summarize
from hearts import HEARTS_PER_FRAME, draw_hearts, move_hearts, new_heart

FOLDER = Path(__file__).parent
HAMSTER_HEIGHT = 600
FRAMES_BEFORE_SWITCH = 5


def load_faces():
    """Load every picture in the faces folder, stored by its file name."""
    faces = {}
    for path in (FOLDER / "faces").glob("*.png"):
        picture = cv2.imread(str(path))
        scale = HAMSTER_HEIGHT / picture.shape[0]
        faces[path.stem] = cv2.resize(picture, None, fx=scale, fy=scale)
    return faces


def make_trackers():
    """Create the face tracker and the hand tracker."""
    face_options = vision.FaceLandmarkerOptions(
        base_options=mp_tasks.BaseOptions(
            model_asset_path=str(FOLDER / "models" / "face_landmarker.task")
        ),
        running_mode=vision.RunningMode.VIDEO,
        output_face_blendshapes=True,
        output_facial_transformation_matrixes=True,
    )
    hand_options = vision.HandLandmarkerOptions(
        base_options=mp_tasks.BaseOptions(
            model_asset_path=str(FOLDER / "models" / "hand_landmarker.task")
        ),
        running_mode=vision.RunningMode.VIDEO,
        num_hands=2,
    )
    face_tracker = vision.FaceLandmarker.create_from_options(face_options)
    hand_tracker = vision.HandLandmarker.create_from_options(hand_options)
    return face_tracker, hand_tracker


def read_person(frame, face_tracker, hand_tracker, timestamp):
    """Return the face levels and the hands seen in one camera picture."""
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
    face_result = face_tracker.detect_for_video(image, timestamp)
    hand_result = hand_tracker.detect_for_video(image, timestamp)

    scores = {}
    tilt = 0
    if face_result.face_blendshapes:
        for shape in face_result.face_blendshapes[0]:
            scores[shape.category_name] = shape.score
        tilt = head_tilt(face_result.facial_transformation_matrixes[0])

    height, width = frame.shape[:2]
    hands = []
    for points in hand_result.hand_landmarks:
        hands.append([(point.x * width, point.y * height) for point in points])
    return summarize(scores, tilt), hands


def draw_levels(frame, levels, hands, face_name):
    """Write the live numbers on the camera picture."""
    lines = [f"{name}: {level:.2f}" for name, level in levels.items()]
    lines.append(f"hands: {len(hands)}")
    for hand in hands:
        lines.append(f"fingertip gap: {fingertip_gap(hand):.2f}")
    lines.append(f"hamster: {face_name}")
    for row, text in enumerate(lines):
        position = (20, 40 + row * 35)
        cv2.putText(frame, text, position, cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 200, 0), 2)


def open_camera():
    """Open the webcam, giving the person time to answer the permission question."""
    for attempt in range(15):
        camera = cv2.VideoCapture(0)
        if camera.isOpened():
            return camera
        print("Waiting for the camera. If your computer asks for permission, click Allow.")
        time.sleep(2)
    return None


def main():
    camera = open_camera()
    if camera is None:
        print("The camera did not open. See 'If the camera does not open' in README.md.")
        return

    faces = load_faces()
    face_tracker, hand_tracker = make_trackers()

    current = "calm"
    candidate = "calm"
    frames_seen = 0
    hearts = []

    while True:
        working, frame = camera.read()
        if not working:
            print("The camera stopped sending pictures.")
            break

        frame = cv2.flip(frame, 1)
        timestamp = int(time.monotonic() * 1000)
        levels, hands = read_person(frame, face_tracker, hand_tracker, timestamp)

        wanted = choose_face(levels, hands)
        if wanted == candidate:
            frames_seen += 1
        else:
            candidate = wanted
            frames_seen = 1
        if frames_seen >= FRAMES_BEFORE_SWITCH:
            current = candidate

        if current == "finger_heart":
            for number in range(HEARTS_PER_FRAME):
                hearts.append(new_heart())
        hearts = move_hearts(hearts)

        hamster = faces[current].copy()
        draw_hearts(hamster, hearts)
        draw_hearts(frame, hearts)
        draw_levels(frame, levels, hands, current)
        cv2.imshow("You", frame)
        cv2.imshow("Hamster", hamster)

        if cv2.waitKey(1) == ord("q"):
            break

    camera.release()
    cv2.destroyAllWindows()
    face_tracker.close()
    hand_tracker.close()


if __name__ == "__main__":
    main()
