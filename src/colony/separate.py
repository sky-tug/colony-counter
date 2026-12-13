"""Mesafe dönüşümü ve havza dönüşümü ile birbirine değen kolonileri ayırma.

1. Mesafe dönüşümü: her ön plan pikseline en yakın arka plan pikseline uzaklık yazılır.
   Yuvarlak bir koloninin merkezi en uzak noktadır, yani bir tepe olur.
2. Yerel tepeler işaretçi olarak alınır (her tepe = bir koloni).
3. Havza dönüşümü -mesafe yüzeyinde işaretçilerden su basar; sular buluştuğu yerde sınır çizilir.
İşaretçi kullanmadan havza her küçük çukuru ayrı bölge yapar (aşırı bölütleme).
"""
import numpy as np
from scipy import ndimage
from skimage.feature import peak_local_max
from skimage.measure import label
from skimage.segmentation import watershed


def split_touching(binary, min_distance):
    """İkili maskeden etiket görüntüsü döndürür; değen koloniler ayrı etiket alır."""
    fg = binary > 0
    dist = ndimage.distance_transform_edt(fg)
    blobs = label(fg)
    peaks = peak_local_max(dist, min_distance=min_distance, labels=blobs, exclude_border=False)
    markers = np.zeros(fg.shape, dtype=np.int32)
    markers[tuple(peaks.T)] = np.arange(1, len(peaks) + 1)
    labels = watershed(-dist, markers, mask=fg)
    return labels, dist
