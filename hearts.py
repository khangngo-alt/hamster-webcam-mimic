"""Hearts that float up the screen like balloons."""

import math
import random

import cv2
import numpy as np

HEARTS_PER_FRAME = 2
COLORS = [(60, 40, 235), (150, 90, 255), (190, 140, 255)]  # red and two pinks, as blue, green, red
WHITE = (255, 255, 255)


def make_heart_shape():
    """Return the outline of a heart as points between about -1 and 1."""
    points = []
    for degrees in range(0, 360, 10):
        t = math.radians(degrees)
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        points.append((x / 16, -y / 16))
    return np.array(points)


HEART_SHAPE = make_heart_shape()


def new_heart():
    """Make one heart just below the screen, with a random place, size, speed and color."""
    return {
        "x": random.uniform(0, 1),
        "y": 1.1,
        "size": random.uniform(0.03, 0.08),
        "speed": random.uniform(0.008, 0.02),
        "color": random.choice(COLORS),
    }


def move_hearts(hearts):
    """Move every heart up, and drop the ones that have left the top."""
    for heart in hearts:
        heart["y"] -= heart["speed"]
    return [heart for heart in hearts if heart["y"] > -0.1]


def draw_hearts(picture, hearts):
    """Draw every heart on the picture."""
    height, width = picture.shape[:2]
    for heart in hearts:
        sway = 0.02 * math.sin(heart["y"] * 12)
        center = np.array([(heart["x"] + sway) * width, heart["y"] * height])
        size = heart["size"] * height
        outline = (center + HEART_SHAPE * size).astype(np.int32)
        cv2.fillPoly(picture, [outline], heart["color"], cv2.LINE_AA)
        shine = (int(center[0] - size * 0.45), int(center[1] - size * 0.35))
        cv2.circle(picture, shine, int(size * 0.15), WHITE, -1, cv2.LINE_AA)
