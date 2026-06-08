from dataclasses import dataclass
from algorithms.extreme_point import ExtremePointPacker, ItemToPack, PackResult
from algorithms.rotations import get_rotation_index


@dataclass
class BoxSpec:
    id: int
    name: str
    inner_length: float
    inner_width: float
    inner_height: float
    max_weight: float
    cost: float

    @property
    def volume(self) -> float:
        return self.inner_length * self.inner_width * self.inner_height


VOLUMETRIC_DIVISOR = 5_000_000.0
BASE_RATE_PER_KG = 8.0


def generate_colors(n: int) -> list[str]:
    colors = []
    for i in range(n):
        hue = (i * 137.508) % 360
        r, g, b = _hsv_to_rgb(hue / 360, 0.7, 0.9)
        colors.append(f"#{int(r*255):02x}{int(g*255):02x}{int(b*255):02x}")
    return colors


def _hsv_to_rgb(h: float, s: float, v: float) -> tuple[float, float, float]:
    if s == 0:
        return v, v, v
    i = int(h * 6)
    f = h * 6 - i
    p = v * (1 - s)
    q = v * (1 - s * f)
    t = v * (1 - s * (1 - f))
    i %= 6
    if i == 0: return v, t, p
    if i == 1: return q, v, p
    if i == 2: return p, v, t
    if i == 3: return p, q, v
    if i == 4: return t, p, v
    return v, p, q


def _estimate_shipping_cost(box_spec: BoxSpec, actual_weight: float) -> float:
    volumetric_weight = box_spec.volume / VOLUMETRIC_DIVISOR
    billable_weight = max(actual_weight / 1000.0, volumetric_weight)
    return round(billable_weight * BASE_RATE_PER_KG, 2)


def _try_pack_into_box(items: list[ItemToPack], box_spec: BoxSpec) -> PackResult | None:
    """Try packing items into a specific box type, return result or None if nothing fits."""
    packer = ExtremePointPacker(
        box_spec.inner_length, box_spec.inner_width,
        box_spec.inner_height, box_spec.max_weight,
    )
    result = packer.pack(items)
    if result.placements:
        return result
    return None


def _evaluate_box_for_batch(items: list[ItemToPack], box_spec: BoxSpec, strategy: str) -> tuple[float, PackResult] | None:
    """
    Try packing items into box_spec, return (score, result).
    Lower score = better choice for this strategy.
    """
    result = _try_pack_into_box(items, box_spec)
    if not result:
        return None

    placed_count = len(result.placements)
    if placed_count == 0:
        return None

    utilization = result.utilization

    if strategy == "minimize_boxes":
        # Maximize items per box (fewer boxes needed), then utilization
        score = -placed_count * 1000 + (100 - utilization)
    elif strategy == "minimize_cost":
        # Minimize cost per item placed
        total_cost = box_spec.cost + _estimate_shipping_cost(box_spec, sum(p.weight for p in result.placements))
        score = total_cost / placed_count
    else:
        # best_fit: maximize utilization
        score = -utilization

    return (score, result)


def pack_order(items: list[ItemToPack], box_specs: list[BoxSpec], optimize_for: str = "utilization") -> list[dict]:
    strategies = ["minimize_boxes", "minimize_cost", "best_fit"]
    solutions = []
    seen_signatures = set()

    for strategy in strategies:
        result = _pack_with_strategy(items, box_specs, strategy)
        if result:
            sig = (result["total_boxes"], round(result["avg_utilization_pct"]))
            if sig not in seen_signatures:
                seen_signatures.add(sig)
                solutions.append(result)

    if optimize_for == "cost":
        solutions.sort(key=lambda s: s["estimated_shipping_cost"] + s["total_cost"])
    elif optimize_for == "boxes":
        solutions.sort(key=lambda s: (s["total_boxes"], -s["avg_utilization_pct"]))
    else:
        solutions.sort(key=lambda s: -s["avg_utilization_pct"])

    return solutions[:3]


def _pack_with_strategy(items: list[ItemToPack], box_specs: list[BoxSpec], strategy: str) -> dict | None:
    remaining = list(items)
    packed_boxes = []
    colors = generate_colors(len(items))
    color_map = {item.index: colors[i] for i, item in enumerate(items)}

    while remaining:
        # Try ALL box types for the current remaining items, pick the best
        best_score = float('inf')
        best_result: PackResult | None = None
        best_box: BoxSpec | None = None

        for box_spec in box_specs:
            # Quick filter: box must be able to hold at least the smallest item
            smallest_item = min(remaining, key=lambda i: i.length * i.width * i.height)
            min_dims = sorted([smallest_item.length, smallest_item.width, smallest_item.height])
            box_sorted = sorted([box_spec.inner_length, box_spec.inner_width, box_spec.inner_height])
            if not all(m <= b + 0.01 for m, b in zip(min_dims, box_sorted)):
                continue

            evaluation = _evaluate_box_for_batch(remaining, box_spec, strategy)
            if evaluation is None:
                continue

            score, result = evaluation
            if score < best_score:
                best_score = score
                best_result = result
                best_box = box_spec

        if best_result is None or best_box is None:
            break

        # Record the best packing
        placed_items = []
        for p in best_result.placements:
            item = next(i for i in remaining if i.index == p.item_index)
            placed_items.append({
                "product_id": item.product_id,
                "product_name": item.product_name,
                "position": [p.x, p.y, p.z],
                "dimensions": [p.length, p.width, p.height],
                "rotation": get_rotation_index(
                    (item.length, item.width, item.height),
                    (p.length, p.width, p.height)
                ),
                "color": color_map.get(p.item_index, "#888888"),
                "weight": p.weight,
                "is_fragile": p.is_fragile,
            })

        box_weight = sum(p.weight for p in best_result.placements)
        packed_boxes.append({
            "box_type_id": best_box.id,
            "box_name": best_box.name,
            "box_dimensions": [best_box.inner_length, best_box.inner_width, best_box.inner_height],
            "items": placed_items,
            "total_weight": box_weight,
            "utilization_pct": best_result.utilization,
            "estimated_cost": best_box.cost,
            "shipping_cost": _estimate_shipping_cost(best_box, box_weight),
        })

        placed_indices = {p.item_index for p in best_result.placements}
        remaining = [i for i in remaining if i.index not in placed_indices]

    if not packed_boxes:
        return None

    total_cost = sum(b["estimated_cost"] for b in packed_boxes)
    total_shipping = sum(b["shipping_cost"] for b in packed_boxes)
    avg_util = sum(b["utilization_pct"] for b in packed_boxes) / len(packed_boxes)
    total_vol_used = sum(
        sum(item["dimensions"][0] * item["dimensions"][1] * item["dimensions"][2] for item in b["items"])
        for b in packed_boxes
    )
    total_box_vol = sum(
        b["box_dimensions"][0] * b["box_dimensions"][1] * b["box_dimensions"][2]
        for b in packed_boxes
    )

    return {
        "strategy": strategy,
        "boxes": packed_boxes,
        "total_boxes": len(packed_boxes),
        "total_cost": total_cost,
        "avg_utilization_pct": round(avg_util, 1),
        "total_volume_used": round(total_vol_used, 0),
        "total_box_volume": round(total_box_vol, 0),
        "estimated_shipping_cost": round(total_shipping, 2),
    }
