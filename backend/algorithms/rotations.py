def get_orientations(l: float, w: float, h: float, constraint: str) -> list[tuple[float, float, float]]:
    if constraint == "no_rotate":
        return [(l, w, h)]

    if constraint == "this_side_up":
        orientations = {(l, w, h), (w, l, h)}
        return list(orientations)

    all_rotations = {
        (l, w, h), (l, h, w),
        (w, l, h), (w, h, l),
        (h, l, w), (h, w, l),
    }
    return list(all_rotations)


def get_rotation_index(original: tuple[float, float, float], rotated: tuple[float, float, float]) -> int:
    l, w, h = original
    all_rotations = [
        (l, w, h), (l, h, w),
        (w, l, h), (w, h, l),
        (h, l, w), (h, w, l),
    ]
    for i, r in enumerate(all_rotations):
        if abs(r[0] - rotated[0]) < 0.01 and abs(r[1] - rotated[1]) < 0.01 and abs(r[2] - rotated[2]) < 0.01:
            return i
    return 0
