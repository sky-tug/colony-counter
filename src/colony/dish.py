"""Finding the Petri dish with the Hough circle transform, and the dish mask.

Idea: the dish rim is the largest circle in the image. Every edge pixel votes for
all centres (a, b) that could lie at distance r from it:
    (x - a)^2 + (y - b)^2 = r^2
The (a, b, r) with the most votes is the dish centre and radius.
"""
import cv2
import numpy as np


def find_dish(gray, p):
    """Finds the dish in a grey image. Returns (cx, cy, r), or None if no circle is found.

    p: the 'dish' section of the config.
    """
    smooth = cv2.medianBlur(gray, p["blur_ksize"])
    short_side = min(gray.shape[:2])
    circles = cv2.HoughCircles(
        smooth,
        cv2.HOUGH_GRADIENT,
        dp=p["dp"],
        minDist=short_side,                     # only one dish; do not look for a second circle
        param1=p["canny_high"],
        param2=p["accumulator_threshold"],
        minRadius=int(p["min_radius_frac"] * short_side),
        maxRadius=int(p["max_radius_frac"] * short_side),
    )
    if circles is None:
        return None
    cx, cy, r = circles[0][0]                   # the circle with the most votes comes first
    return float(cx), float(cy), float(r)


def dish_mask(shape, circle, margin_frac):
    """Mask that is 255 inside the dish and 0 outside. The radius is shrunk by margin_frac."""
    mask = np.zeros(shape[:2], dtype=np.uint8)
    if circle is None:
        mask[:] = 255                           # no dish found: use the whole image
        return mask
    cx, cy, r = circle
    r_inner = int(r * (1 - margin_frac))
    cv2.circle(mask, (int(cx), int(cy)), r_inner, 255, thickness=-1)
    return mask
