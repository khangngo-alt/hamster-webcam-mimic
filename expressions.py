"""Decides which hamster matches what the person is doing."""

import math

# How strong a movement must be before it counts (0.0 = none, 1.0 = maximum).
# Lower a number if the hamster misses you. Raise it if it reacts too easily.
SMILE_LEVEL = 0.45
MOUTH_OPEN_LEVEL = 0.40
TEETH_LEVEL = 0.45
BROWS_DOWN_LEVEL = 0.45
LOOK_DOWN_LEVEL = 0.45
HEAD_DOWN_LEVEL = 0.50

# How close fingertips must be to count as touching (1.0 = the length of your palm).
# Raise it if your hearts are missed. Lower it if other hand shapes show the heart.
TOUCH_GAP = 0.65

# MediaPipe marks 21 points on each hand. These are the numbers of the ones we use.
WRIST = 0
THUMB_TIP = 4
INDEX_KNUCKLE = 5
INDEX_TIP = 8
MIDDLE_KNUCKLE = 9
OTHER_FINGERS = [(9, 12), (13, 16), (17, 20)]  # (knuckle, tip) of the last three


def average(scores, name):
    """Average the left and right score of one movement."""
    return (scores.get(name + "Left", 0) + scores.get(name + "Right", 0)) / 2


def head_tilt(matrix):
    """Return how far the head tips down (0.0 = level, 1.0 = 45 degrees)."""
    angle = math.atan2(-matrix[1][2], matrix[2][2])
    return math.degrees(angle) / 45


def summarize(scores, tilt):
    """Boil everything MediaPipe says about a face down to six numbers."""
    return {
        "smile": average(scores, "mouthSmile"),
        "mouth_open": scores.get("jawOpen", 0),
        "teeth": average(scores, "mouthLowerDown"),
        "brows_down": average(scores, "browDown"),
        "look_down": average(scores, "eyeLookDown"),
        "head_down": tilt,
    }


def palm_size(hand):
    """Distance from the wrist to the middle knuckle."""
    return math.dist(hand[WRIST], hand[MIDDLE_KNUCKLE])


def fingertip_gap(hand):
    """Distance between the thumb tip and index tip, measured in palms."""
    return math.dist(hand[THUMB_TIP], hand[INDEX_TIP]) / palm_size(hand)


def reach(hand, knuckle, tip):
    """Near 1 or less for a folded finger, almost 2 for a straight one."""
    return math.dist(hand[WRIST], hand[tip]) / math.dist(hand[WRIST], hand[knuckle])


def is_finger_heart(hand):
    """Thumb and index finger cross, pointing up, with the other fingers folded."""
    if fingertip_gap(hand) > TOUCH_GAP:
        return False
    if hand[INDEX_TIP][1] > hand[WRIST][1]:
        return False
    if reach(hand, INDEX_KNUCKLE, INDEX_TIP) < 1.0:
        return False
    return all(reach(hand, knuckle, tip) < 1.25 for knuckle, tip in OTHER_FINGERS)


def is_two_hand_heart(hands):
    """Both index fingers touch at the top and both thumbs touch below them."""
    if len(hands) != 2:
        return False
    first, second = hands
    limit = TOUCH_GAP * palm_size(first)
    index_tips_touch = math.dist(first[INDEX_TIP], second[INDEX_TIP]) < limit
    thumbs_touch = math.dist(first[THUMB_TIP], second[THUMB_TIP]) < limit
    thumbs_below = first[THUMB_TIP][1] > first[INDEX_TIP][1]
    return index_tips_touch and thumbs_touch and thumbs_below


def choose_face(levels, hands):
    """Return the name of the hamster to show. The first match wins."""
    if is_two_hand_heart(hands) or any(is_finger_heart(hand) for hand in hands):
        return "finger_heart"
    if levels["head_down"] > HEAD_DOWN_LEVEL or levels["look_down"] > LOOK_DOWN_LEVEL:
        return "writing"
    if len(hands) == 2:
        return "six_seven"

    if levels["mouth_open"] > MOUTH_OPEN_LEVEL:
        return "laughing"
    if levels["teeth"] > TEETH_LEVEL:
        return "gritted_teeth"
    if levels["smile"] > SMILE_LEVEL:
        return "laughing"
    if levels["brows_down"] > BROWS_DOWN_LEVEL:
        return "suspicious"
    return "calm"
