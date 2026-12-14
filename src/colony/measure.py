"""Connected component analysis, area and circularity.

Circularity: C = 4 * pi * A / P^2   (A: area, P: perimeter). 1 for a perfect disc, smaller for elongated shapes.
"""
import math

from skimage import measure


def label_components(binary, connectivity):
    """Labels the connected components of a binary image."""
    conn = 1 if connectivity == 4 else 2               # skimage: 1 -> 4-connectivity, 2 -> 8-connectivity
    return measure.label(binary > 0, connectivity=conn)


def regions(labels, min_area, min_circularity):
    """Returns centre, area and circularity per region; drops small and non-round regions."""
    out = []
    for r in measure.regionprops(labels):
        if r.area < min_area:
            continue
        circ = 4 * math.pi * r.area / r.perimeter ** 2 if r.perimeter > 0 else 0.0
        if circ < min_circularity:
            continue
        cy, cx = r.centroid
        out.append({"x": cx, "y": cy, "area": int(r.area), "circularity": round(min(circ, 1.0), 3)})
    return out
