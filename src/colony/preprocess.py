"""Aydınlatma düzeltme ve kontrast iyileştirme.

Aydınlatma düzeltme: Arka plan yavaş değişir, koloniler küçüktür. Koloniden büyük
bir ortanca süzgeç kolonileri siler, sadece arka planı (ışık dağılımını) bırakır:
    arka_plan = ortanca(görüntü, k)      düzeltilmiş = görüntü - arka_plan
CLAHE: Görüntüyü döşemelere böler, her döşemede histogram eşitler. Kırpma sınırı,
histogramdaki tepeleri keserek gürültünün aşırı büyütülmesini önler.
"""
import cv2
import numpy as np


def correct_illumination(channel, mask, ksize):
    """Arka planı ortanca süzgeçle kestirir ve çıkarır (koloniler parlak varsayılır)."""
    filled = channel.copy()
    filled[mask == 0] = int(np.median(channel[mask > 0]))   # kap dışı karanlık alan kestirimi bozmasın
    background = cv2.medianBlur(filled, ksize)
    corrected = cv2.subtract(filled, background)              # 0'ın altı 0 olur
    corrected[mask == 0] = 0
    return corrected, background


def apply_clahe(channel, clip, tile):
    clahe = cv2.createCLAHE(clipLimit=clip, tileGridSize=(tile, tile))
    return clahe.apply(channel)
