"""Otsu and adaptive thresholding, morphological cleaning.

Otsu: choose the threshold t that maximises the between-class variance:
    sigma_B^2(t) = w0(t) * w1(t) * (mu0(t) - mu1(t))^2
Opening = erosion then dilation  -> removes small bright noise.
Closing = dilation then erosion  -> fills small holes.
"""
import cv2
import numpy as np
from scipy import ndimage


def otsu_in_mask(gray, mask, polarity="bright"):
    """Computes the threshold from pixels inside the dish only. Returns a binary image (0/255) and the threshold."""
    inside = gray[mask > 0].reshape(-1, 1)            # cv2.threshold needs a 2-D array
    t, _ = cv2.threshold(inside, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    fg = gray > t if polarity == "bright" else gray <= t
    binary = (fg & (mask > 0)).astype(np.uint8) * 255
    return binary, t


def adaptive_in_mask(gray, mask, block, C, polarity="bright"):
    """Local thresholding: each pixel is compared with the mean of its own block x block neighbourhood."""
    mode = cv2.THRESH_BINARY if polarity == "bright" else cv2.THRESH_BINARY_INV
    binary = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_MEAN_C, mode, block, C)
    binary[mask == 0] = 0
    return binary


def clean(binary, open_ksize, close_ksize):
    """Opening, closing and hole filling."""
    k_open = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (open_ksize, open_ksize))
    k_close = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (close_ksize, close_ksize))
    out = cv2.morphologyEx(binary, cv2.MORPH_OPEN, k_open)
    out = cv2.morphologyEx(out, cv2.MORPH_CLOSE, k_close)
    out = ndimage.binary_fill_holes(out > 0).astype(np.uint8) * 255
    return out
