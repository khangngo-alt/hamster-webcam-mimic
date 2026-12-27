"""Decides which hamster matches what the person is doing."""

import math

# How strong a movement must be before it counts (0.0 = none, 1.0 = maximum).
# Lower a number if the hamster misses you. Raise it if it reacts too easily.
SMILE_LEVEL = 0.45
MOUTH_OPEN_LEVEL = 0.40
TEETH_LEVEL = 0.45
BROWS_DOWN_LEVEL = 0.45
LOOK_DOWN_LEVEL = 0.55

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


def summarize(scores):
    """Boil MediaPipe's 52 face scores down to the five we care about."""
    return {
        "smile": average(scores, "mouthSmile"),
        "mouth_open": scores.get("jawOpen", 0),
        "teeth": average(scores, "mouthLowerDown"),
        "brows_down": average(scores, "browDown"),
        "look_down": average(scores, "eyeLookDown"),
    }


def is_raised(hand, knuckle, tip):
    """A finger is raised when its tip is farther from the wrist than its knuckle."""
    return math.dist(hand[WRIST], hand[tip]) > 1.1 * math.dist(hand[WRIST], hand[knuckle])


def is_finger_heart(hand):
    """Thumb and index finger meet while the other three fingers are folded."""
    palm = math.dist(hand[WRIST], hand[MIDDLE_KNUCKLE])
    tips_meet = math.dist(hand[THUMB_TIP], hand[INDEX_TIP]) < 0.5 * palm
    index_raised = is_raised(hand, INDEX_KNUCKLE, INDEX_TIP)
    others_raised = any(is_raised(hand, knuckle, tip) for knuckle, tip in OTHER_FINGERS)
    return tips_meet and index_raised and not others_raised


def choose_face(levels, hands):
    """Return the name of the hamster to show. The first match wins."""
    if any(is_finger_heart(hand) for hand in hands):
        return "finger_heart"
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
    if levels["look_down"] > LOOK_DOWN_LEVEL:
        return "writing"
    return "calm"
