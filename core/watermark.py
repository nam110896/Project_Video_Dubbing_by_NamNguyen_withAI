"""Normalized rectangles refer to the displayed, rotated frame."""

import math


def checked(boxes):
    try:
        if len(boxes) > 20:
            raise ValueError
        result = []
        for box in boxes:
            l, t, r, b = map(float, box)
            if not (0 <= l < r <= 1 and 0 <= t < b <= 1):
                raise ValueError
            result.append((l, t, r, b))
        return result
    except (TypeError, ValueError, OverflowError):
        raise ValueError(
            "Vùng watermark không hợp lệ. Hãy chọn lại tối đa 20 vùng."
        ) from None


def pixels(video):
    w, h = video["width"], video["height"]
    if video.get("rotation", 0) % 180:
        w, h = h, w
    for l, t, r, b in checked(video.get("masks", [])):
        yield math.floor(l * w), math.floor(t * h), math.ceil(r * w), math.ceil(b * h)


def intersections(video, x, y, width, height):
    for l, t, r, b in pixels(video):
        left, top = max(0, l - x), max(0, t - y)
        right, bottom = min(width, r - x), min(height, b - y)
        if left < right and top < bottom:
            yield slice(top, bottom), slice(left, right)


def export_filter(video):
    boxes = list(pixels(video))
    if not boxes:
        return ""
    # Pad so the filter can interpolate even when a logo touches an edge.
    chain = ["pad=iw+8:ih+8:4:4"]
    for l, t, r, b in boxes:
        chain.append(f"delogo=x={l + 4}:y={t + 4}:w={max(2, r - l)}:h={max(2, b - t)}")
    chain.append("crop=iw-8:ih-8:4:4:exact=1")
    return ",".join(chain) + ","
