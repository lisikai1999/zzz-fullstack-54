from algorithms.constraints import Placement


def score_placement(x: float, y: float, z: float,
                    item_dims: tuple[float, float, float],
                    placements: list[Placement],
                    box_dims: tuple[float, float, float],
                    item_weight: float,
                    is_fragile: bool) -> float:
    score = 0.0
    il, iw, ih = item_dims

    # 1. Prefer lower z (heavy on bottom)
    score += z * 2.5

    # 2. Contact area — strongly reward tight packing against neighbors
    contact = _compute_contact_area(x, y, z, il, iw, ih, placements, box_dims)
    item_surface = 2 * (il * iw + il * ih + iw * ih)
    contact_ratio = contact / item_surface if item_surface > 0 else 0
    score -= contact_ratio * 50.0

    # 3. Void penalty — aggressively penalize gaps between item and nearest neighbors
    void_score = _compute_void_penalty(x, y, z, il, iw, ih, placements, box_dims)
    score += void_score

    # 4. Corner-first preference: reward positions closer to origin
    # This fills the box from back-bottom-left, creating dense packing
    normalized_pos = (x / box_dims[0] + y / box_dims[1] + z / box_dims[2]) / 3.0
    score += normalized_pos * 8.0

    # 5. Fragile items prefer high positions
    if is_fragile:
        remaining_height = box_dims[2] - (z + ih)
        score -= remaining_height * 3.0

    # 6. Heavy items near base center for CoG
    cx = x + il / 2
    cy = y + iw / 2
    center_x = box_dims[0] / 2
    center_y = box_dims[1] / 2
    dist = ((cx - center_x) ** 2 + (cy - center_y) ** 2) ** 0.5
    max_dist = ((box_dims[0] / 2) ** 2 + (box_dims[1] / 2) ** 2) ** 0.5
    if max_dist > 0:
        score += (dist / max_dist) * item_weight * 0.003

    return score


def _compute_void_penalty(x: float, y: float, z: float,
                          l: float, w: float, h: float,
                          placements: list[Placement],
                          box_dims: tuple[float, float, float]) -> float:
    """
    Penalize gaps between the item and its nearest neighbor/wall in each direction.
    A gap means wasted space that likely can't be filled later.
    """
    penalty = 0.0

    # Find nearest obstacle in each of 6 directions
    # -X direction (left gap)
    gap_left = x  # distance to left wall
    for p in placements:
        if (p.y < y + w and p.y + p.width > y and p.z < z + h and p.z + p.height > z):
            if p.x + p.length <= x:
                gap_left = min(gap_left, x - (p.x + p.length))
    # -Y direction (front gap)
    gap_front = y
    for p in placements:
        if (p.x < x + l and p.x + p.length > x and p.z < z + h and p.z + p.height > z):
            if p.y + p.width <= y:
                gap_front = min(gap_front, y - (p.y + p.width))
    # -Z direction (bottom gap — should be 0 if supported)
    gap_bottom = z
    for p in placements:
        if (p.x < x + l and p.x + p.length > x and p.y < y + w and p.y + p.width > y):
            if p.z + p.height <= z:
                gap_bottom = min(gap_bottom, z - (p.z + p.height))

    # Penalize small unusable gaps heavily (< smallest possible item dimension)
    # Large gaps are less bad because another item might fill them
    min_item_dim = 20.0  # approximate minimum item dimension in mm
    for gap in [gap_left, gap_front, gap_bottom]:
        if 0.5 < gap < min_item_dim:
            # Unusable gap — heavy penalty
            penalty += gap * 0.8
        elif gap >= min_item_dim:
            # Usable gap — mild penalty
            penalty += gap * 0.15

    return penalty


def _compute_contact_area(x: float, y: float, z: float,
                          l: float, w: float, h: float,
                          placements: list[Placement],
                          box_dims: tuple[float, float, float]) -> float:
    """Compute total contact surface area between new item and existing items + walls."""
    contact = 0.0

    # Contact with box walls
    if x < 0.5:
        contact += w * h
    if abs(x + l - box_dims[0]) < 0.5:
        contact += w * h
    if y < 0.5:
        contact += l * h
    if abs(y + w - box_dims[1]) < 0.5:
        contact += l * h
    if z < 0.5:
        contact += l * w

    # Contact with placed items (face-to-face adjacency)
    for p in placements:
        if abs((p.x + p.length) - x) < 0.5:
            ov_y = max(0.0, min(y + w, p.y + p.width) - max(y, p.y))
            ov_z = max(0.0, min(z + h, p.z + p.height) - max(z, p.z))
            contact += ov_y * ov_z
        if abs(p.x - (x + l)) < 0.5:
            ov_y = max(0.0, min(y + w, p.y + p.width) - max(y, p.y))
            ov_z = max(0.0, min(z + h, p.z + p.height) - max(z, p.z))
            contact += ov_y * ov_z
        if abs((p.y + p.width) - y) < 0.5:
            ov_x = max(0.0, min(x + l, p.x + p.length) - max(x, p.x))
            ov_z = max(0.0, min(z + h, p.z + p.height) - max(z, p.z))
            contact += ov_x * ov_z
        if abs(p.y - (y + w)) < 0.5:
            ov_x = max(0.0, min(x + l, p.x + p.length) - max(x, p.x))
            ov_z = max(0.0, min(z + h, p.z + p.height) - max(z, p.z))
            contact += ov_x * ov_z
        if abs((p.z + p.height) - z) < 0.5:
            ov_x = max(0.0, min(x + l, p.x + p.length) - max(x, p.x))
            ov_y = max(0.0, min(y + w, p.y + p.width) - max(y, p.y))
            contact += ov_x * ov_y
        if abs(p.z - (z + h)) < 0.5:
            ov_x = max(0.0, min(x + l, p.x + p.length) - max(x, p.x))
            ov_y = max(0.0, min(y + w, p.y + p.width) - max(y, p.y))
            contact += ov_x * ov_y

    return contact
