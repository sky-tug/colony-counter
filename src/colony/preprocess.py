"""Illumination correction and contrast enhancement.

Illumination correction: the background changes slowly and colonies are small. A median
filter larger than a colony removes the colonies and leaves only the background (the light):
    background = median(image, k)      corrected = image - background
CLAHE: splits the image into tiles and equalises the histogram in each tile. The clip limit
cuts histogram peaks so that noise is not amplified too much.
"""
import cv2
import numpy as np


def correct_illumination(channel, mask, ksize):
    """Estimates the background with a median filter and subtracts it (colonies assumed bright)."""
    filled = channel.copy()
    filled[mask == 0] = int(np.median(channel[mask > 0]))   # keep the dark area outside the dish from biasing the estimate
    background = cv2.medianBlur(filled, ksize)
    corrected = cv2.subtract(filled, background)              # values below 0 become 0
    corrected[mask == 0] = 0
    return corrected, background


def apply_clahe(channel, clip, tile):
    clahe = cv2.createCLAHE(clipLimit=clip, tileGridSize=(tile, tile))
    return clahe.apply(channel)
