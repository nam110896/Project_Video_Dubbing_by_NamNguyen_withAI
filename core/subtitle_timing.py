from .subtitle_processor import alike


def same(a, b):
    return alike(a[0], b[0]) and (not a[0] or abs(a[2] - b[2]) < 0.32)


def boundary(lo, hi, previous, sample):
    while hi - lo > 0.085:
        mid = (lo + hi) / 2
        if same(previous, sample(mid)):
            lo = mid
        else:
            hi = mid
    return round((lo + hi) / 2, 3)
