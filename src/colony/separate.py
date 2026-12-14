"""Separating touching colonies with the distance transform and the watershed transform.

1. Distance transform: each foreground pixel gets its distance to the nearest background pixel.
   The centre of a round colony is the farthest point, so it becomes a peak.
2. Local peaks are taken as markers (each peak = one colony).
3. Watershed floods the -distance surface from the markers; a boundary is drawn where floods meet.
Without markers, watershed makes every small minimum its own region (over-segmentation).
"""
import numpy as np
from scipy import ndimage
from skimage.feature import peak_local_max
from skimage.measure import label
from skimage.segmentation import watershed


def split_touching(binary, min_distance):
    """Returns a label image from a binary mask; touching colonies get separate labels."""
    fg = binary > 0
    dist = ndimage.distance_transform_edt(fg)
    blobs = label(fg)
    peaks = peak_local_max(dist, min_distance=min_distance, labels=blobs, exclude_border=False)
    markers = np.zeros(fg.shape, dtype=np.int32)
    markers[tuple(peaks.T)] = np.arange(1, len(peaks) + 1)
    labels = watershed(-dist, markers, mask=fg)
    return labels, dist
