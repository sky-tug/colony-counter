"""Otsu ve uyarlamalı eşikleme, morfolojik temizlik.

Otsu: sınıflar arası varyansı en büyük yapan eşik t seçilir:
    sigma_B^2(t) = w0(t) * w1(t) * (mu0(t) - mu1(t))^2
Açma  = aşınma sonra genleşme -> küçük parlak gürültüyü siler.
Kapama = genleşme sonra aşınma -> küçük delikleri kapatır.
"""
import cv2
import numpy as np
from scipy import ndimage


def otsu_in_mask(gray, mask, polarity="bright"):
    """Eşiği sadece kabın içindeki piksellerden hesaplar. İkili görüntü (0/255) ve eşiği döndürür."""
    inside = gray[mask > 0].reshape(-1, 1)            # cv2.threshold 2 boyutlu dizi ister
    t, _ = cv2.threshold(inside, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    fg = gray > t if polarity == "bright" else gray <= t
    binary = (fg & (mask > 0)).astype(np.uint8) * 255
    return binary, t


def adaptive_in_mask(gray, mask, block, C, polarity="bright"):
    """Yerel eşikleme: her piksel kendi block x block komşuluğunun ortalamasıyla karşılaştırılır."""
    mode = cv2.THRESH_BINARY if polarity == "bright" else cv2.THRESH_BINARY_INV
    binary = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_MEAN_C, mode, block, C)
    binary[mask == 0] = 0
    return binary


def clean(binary, open_ksize, close_ksize):
    """Açma, kapama ve delik doldurma."""
    k_open = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (open_ksize, open_ksize))
    k_close = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (close_ksize, close_ksize))
    out = cv2.morphologyEx(binary, cv2.MORPH_OPEN, k_open)
    out = cv2.morphologyEx(out, cv2.MORPH_CLOSE, k_close)
    out = ndimage.binary_fill_holes(out > 0).astype(np.uint8) * 255
    return out
