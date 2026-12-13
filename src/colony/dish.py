"""Hough daire dönüşümüyle Petri kabını bulma ve kap maskesi.

Fikir: Kabın kenarı görüntüdeki en büyük daire. Her kenar pikseli, kendisinden
r uzaklıkta olabilecek bütün (a, b) merkezlerine oy verir:
    (x - a)^2 + (y - b)^2 = r^2
En çok oy alan (a, b, r) kabın merkezi ve yarıçapıdır.
"""
import cv2
import numpy as np


def find_dish(gray, p):
    """Gri görüntüde kabı bulur. (cx, cy, r) döndürür, bulamazsa None.

    p: config içindeki 'dish' bölümü.
    """
    smooth = cv2.medianBlur(gray, p["blur_ksize"])
    short_side = min(gray.shape[:2])
    circles = cv2.HoughCircles(
        smooth,
        cv2.HOUGH_GRADIENT,
        dp=p["dp"],
        minDist=short_side,                     # tek kap var; ikinci daire arama
        param1=p["canny_high"],
        param2=p["accumulator_threshold"],
        minRadius=int(p["min_radius_frac"] * short_side),
        maxRadius=int(p["max_radius_frac"] * short_side),
    )
    if circles is None:
        return None
    cx, cy, r = circles[0][0]                   # en çok oy alan daire ilk sırada
    return float(cx), float(cy), float(r)


def dish_mask(shape, circle, margin_frac):
    """Kabın içini 255, dışını 0 yapan maske. Yarıçap margin_frac kadar daraltılır."""
    mask = np.zeros(shape[:2], dtype=np.uint8)
    if circle is None:
        mask[:] = 255                           # kap bulunamazsa bütün görüntü kullanılır
        return mask
    cx, cy, r = circle
    r_inner = int(r * (1 - margin_frac))
    cv2.circle(mask, (int(cx), int(cy)), r_inner, 255, thickness=-1)
    return mask
