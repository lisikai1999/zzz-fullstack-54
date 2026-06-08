from dataclasses import dataclass


@dataclass
class Placement:
    item_index: int
    x: float
    y: float
    z: float
    length: float
    width: float
    height: float
    weight: float
    is_fragile: bool
    max_load_capacity: float = 0


def check_support(x: float, y: float, z: float, length: float, width: float,
                  placements: list[Placement], min_support_ratio: float = 0.70) -> bool:
    if z < 0.01:
        return True

    bottom_area = length * width
    if bottom_area < 0.01:
        return False

    supported_area = 0.0
    for p in placements:
        top_of_p = p.z + p.height
        if abs(top_of_p - z) < 0.5:
            overlap_x = max(0.0, min(x + length, p.x + p.length) - max(x, p.x))
            overlap_y = max(0.0, min(y + width, p.y + p.width) - max(y, p.y))
            supported_area += overlap_x * overlap_y

    return (supported_area / bottom_area) >= min_support_ratio


def check_weight_stacking(x: float, y: float, z: float, length: float, width: float,
                          placements: list[Placement]) -> bool:
    for p in placements:
        if not p.is_fragile:
            continue
        if z >= p.z + p.height - 0.5:
            overlap_x = max(0.0, min(x + length, p.x + p.length) - max(x, p.x))
            overlap_y = max(0.0, min(y + width, p.y + p.width) - max(y, p.y))
            if overlap_x > 0.01 and overlap_y > 0.01:
                return False
    return True


def check_load_capacity(x: float, y: float, z: float, length: float, width: float,
                        new_item_weight: float, placements: list[Placement]) -> bool:
    """Check that placing new_item_weight does not exceed load capacity of items below."""
    for p in placements:
        if p.max_load_capacity <= 0:
            continue
        top_of_p = p.z + p.height
        if z < top_of_p - 0.5:
            continue
        overlap_x = max(0.0, min(x + length, p.x + p.length) - max(x, p.x))
        overlap_y = max(0.0, min(y + width, p.y + p.width) - max(y, p.y))
        if overlap_x < 0.01 or overlap_y < 0.01:
            continue
        load_on_p = _compute_load_on_item(p, placements) + new_item_weight
        if load_on_p > p.max_load_capacity:
            return False
    return True


def _compute_load_on_item(target: Placement, placements: list[Placement]) -> float:
    """Sum the weight of all items stacked above target that overlap in x-y."""
    load = 0.0
    for p in placements:
        if p.item_index == target.item_index:
            continue
        if p.z < target.z + target.height - 0.5:
            continue
        overlap_x = max(0.0, min(p.x + p.length, target.x + target.length) - max(p.x, target.x))
        overlap_y = max(0.0, min(p.y + p.width, target.y + target.width) - max(p.y, target.y))
        if overlap_x > 0.01 and overlap_y > 0.01:
            fraction = (overlap_x * overlap_y) / (p.length * p.width)
            load += p.weight * fraction
    return load


def check_center_of_gravity(placements: list[Placement], box_dims: tuple[float, float, float],
                            new_placement: Placement | None = None) -> bool:
    """Check CoG of all placements (optionally including a proposed new one)."""
    all_items = list(placements)
    if new_placement:
        all_items.append(new_placement)

    if not all_items:
        return True

    total_weight = sum(p.weight for p in all_items)
    if total_weight < 0.01:
        return True

    cog_x = sum(p.weight * (p.x + p.length / 2) for p in all_items) / total_weight
    cog_y = sum(p.weight * (p.y + p.width / 2) for p in all_items) / total_weight

    margin = 0.15
    return (box_dims[0] * margin <= cog_x <= box_dims[0] * (1 - margin) and
            box_dims[1] * margin <= cog_y <= box_dims[1] * (1 - margin))


def check_no_overlap(x: float, y: float, z: float, l: float, w: float, h: float,
                     placements: list[Placement]) -> bool:
    for p in placements:
        if (x < p.x + p.length and x + l > p.x and
            y < p.y + p.width and y + w > p.y and
            z < p.z + p.height and z + h > p.z):
            return False
    return True
