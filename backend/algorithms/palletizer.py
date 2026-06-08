from dataclasses import dataclass


@dataclass
class PalletBoxInput:
    index: int
    length: float
    width: float
    height: float
    weight: float


@dataclass
class PlacedPalletBox:
    box_index: int
    x: float
    y: float
    z: float
    length: float
    width: float
    height: float
    layer: int
    rotation_deg: float
    weight: float = 0.0


def palletize(boxes: list[PalletBoxInput], pallet_length: float, pallet_width: float,
              max_height: float, max_weight: float) -> dict:
    """
    Mixed-height layer packing with brick-bond interlocking.
    - Layers accept ALL remaining boxes (no height filtering).
    - Layer height = tallest box placed in that layer.
    - Odd layers use brick-bond: boxes straddle seams of the layer below.
    """
    remaining = sorted(boxes, key=lambda b: b.length * b.width, reverse=True)
    layers: list[list[PlacedPalletBox]] = []
    current_z = 0.0
    layer_index = 0
    total_weight = 0.0

    while remaining:
        if layer_index == 0 or layer_index % 2 == 0:
            placed_in_layer, not_placed = _pack_layer_maxrect(
                remaining, pallet_length, pallet_width,
                current_z, layer_index, total_weight, max_weight, max_height,
            )
        else:
            prev_layer = layers[-1] if layers else []
            placed_in_layer, not_placed = _pack_layer_brick_bond(
                remaining, pallet_length, pallet_width,
                current_z, layer_index, total_weight, max_weight, max_height,
                prev_layer,
            )

        if not placed_in_layer:
            break

        layer_height = max(b.height for b in placed_in_layer)
        for pb in placed_in_layer:
            total_weight += pb.weight

        layers.append(placed_in_layer)
        current_z += layer_height
        layer_index += 1
        remaining = not_placed

    all_placed = [box for layer in layers for box in layer]
    cog = _compute_cog_weighted(all_placed)
    stability = _check_stability(cog, pallet_length, pallet_width)

    result_layers = []
    for i, layer in enumerate(layers):
        pattern = "brick_bond" if i % 2 == 1 else "columnar"
        result_layers.append({
            "layer_index": i,
            "boxes": [
                {
                    "box_index": b.box_index,
                    "position": [b.x, b.y, b.z],
                    "dimensions": [b.length, b.width, b.height],
                    "layer": b.layer,
                    "rotation_deg": b.rotation_deg,
                }
                for b in layer
            ],
            "pattern": pattern,
        })

    return {
        "layers": result_layers,
        "total_height": current_z,
        "total_weight": total_weight,
        "cog": cog,
        "stability_ok": stability,
        "num_pallets": 1,
    }


def _pack_layer_maxrect(boxes: list[PalletBoxInput], pallet_length: float, pallet_width: float,
                        current_z: float, layer_index: int, current_weight: float,
                        max_weight: float, max_height: float
                        ) -> tuple[list[PlacedPalletBox], list[PalletBoxInput]]:
    """
    Pack a layer using maximal rectangles: maintain free rectangles on pallet surface,
    greedily place largest-area box into best-fit free rect. Mixed heights allowed.
    """
    placed: list[PlacedPalletBox] = []
    not_placed: list[PalletBoxInput] = []

    # Free rectangles: list of (x, y, width_avail, height_avail)
    free_rects: list[list[float]] = [[0.0, 0.0, pallet_length, pallet_width]]

    sorted_boxes = sorted(boxes, key=lambda b: b.length * b.width, reverse=True)

    for box in sorted_boxes:
        if current_weight + box.weight > max_weight:
            not_placed.append(box)
            continue
        if current_z + box.height > max_height:
            not_placed.append(box)
            continue

        orientations = [
            (box.length, box.width, 0.0),
            (box.width, box.length, 90.0),
        ]

        best_rect_idx = -1
        best_orient = None
        best_fit_score = float('inf')

        for oi, (bl, bw, rot) in enumerate(orientations):
            for ri, rect in enumerate(free_rects):
                rx, ry, rw, rh = rect
                if bl <= rw + 0.01 and bw <= rh + 0.01:
                    # Best short-side fit: minimize leftover in shorter dimension
                    leftover_w = rw - bl
                    leftover_h = rh - bw
                    fit = min(leftover_w, leftover_h)
                    if fit < best_fit_score:
                        best_fit_score = fit
                        best_rect_idx = ri
                        best_orient = (bl, bw, rot)

        if best_orient is None:
            not_placed.append(box)
            continue

        bl, bw, rot = best_orient
        rect = free_rects[best_rect_idx]
        rx, ry, rw, rh = rect

        placed.append(PlacedPalletBox(
            box_index=box.index,
            x=rx, y=ry, z=current_z,
            length=bl, width=bw, height=box.height,
            layer=layer_index, rotation_deg=rot,
            weight=box.weight,
        ))
        current_weight += box.weight

        # Split the free rectangle (guillotine split, shorter leftover axis)
        del free_rects[best_rect_idx]
        leftover_right = rw - bl
        leftover_top = rh - bw

        # Split along the shorter remainder to create larger usable rects
        if leftover_right > 0.5 and leftover_top > 0.5:
            if leftover_right < leftover_top:
                # Horizontal split
                free_rects.append([rx + bl, ry, leftover_right, bw])
                free_rects.append([rx, ry + bw, rw, leftover_top])
            else:
                # Vertical split
                free_rects.append([rx + bl, ry, leftover_right, rh])
                free_rects.append([rx, ry + bw, bl, leftover_top])
        elif leftover_right > 0.5:
            free_rects.append([rx + bl, ry, leftover_right, rh])
        elif leftover_top > 0.5:
            free_rects.append([rx, ry + bw, rw, leftover_top])

    return placed, not_placed


def _pack_layer_brick_bond(boxes: list[PalletBoxInput], pallet_length: float, pallet_width: float,
                           current_z: float, layer_index: int, current_weight: float,
                           max_weight: float, max_height: float,
                           prev_layer: list[PlacedPalletBox]
                           ) -> tuple[list[PlacedPalletBox], list[PalletBoxInput]]:
    """
    Brick-bond layer: place boxes so they straddle seams in the layer below.
    Each box should sit across the boundary between two adjacent boxes below.
    """
    placed: list[PlacedPalletBox] = []
    not_placed: list[PalletBoxInput] = []

    # Find seam positions from previous layer (x and y edges of placed boxes)
    seam_x_positions = set()
    seam_y_positions = set()
    for pb in prev_layer:
        if 0.5 < pb.x < pallet_length - 0.5:
            seam_x_positions.add(pb.x)
        if 0.5 < pb.x + pb.length < pallet_length - 0.5:
            seam_x_positions.add(pb.x + pb.length)
        if 0.5 < pb.y < pallet_width - 0.5:
            seam_y_positions.add(pb.y)
        if 0.5 < pb.y + pb.width < pallet_width - 0.5:
            seam_y_positions.add(pb.y + pb.width)

    seam_xs = sorted(seam_x_positions)
    seam_ys = sorted(seam_y_positions)

    # Generate candidate positions: for each seam, place box centered on it
    # Also use maxrect free rects for filling gaps
    free_rects: list[list[float]] = [[0.0, 0.0, pallet_length, pallet_width]]

    sorted_boxes = sorted(boxes, key=lambda b: b.length * b.width, reverse=True)

    for box in sorted_boxes:
        if current_weight + box.weight > max_weight:
            not_placed.append(box)
            continue
        if current_z + box.height > max_height:
            not_placed.append(box)
            continue

        orientations = [
            (box.width, box.length, 90.0),  # Prefer rotated for brick bond
            (box.length, box.width, 0.0),
        ]

        best_pos = None
        best_orient = None
        best_score = float('inf')

        for bl, bw, rot in orientations:
            # Strategy: try to center box on seam positions
            candidate_xs = []
            for sx in seam_xs:
                cx = sx - bl / 2
                if cx >= -0.01 and cx + bl <= pallet_length + 0.01:
                    candidate_xs.append(max(0.0, cx))

            candidate_ys = []
            for sy in seam_ys:
                cy = sy - bw / 2
                if cy >= -0.01 and cy + bw <= pallet_width + 0.01:
                    candidate_ys.append(max(0.0, cy))

            # Also try free rect positions as fallback
            for rect in free_rects:
                rx, ry, rw, rh = rect
                if bl <= rw + 0.01 and bw <= rh + 0.01:
                    candidate_xs.append(rx)
                    candidate_ys.append(ry)

            if not candidate_xs:
                candidate_xs = [0.0]
            if not candidate_ys:
                candidate_ys = [0.0]

            for cx in candidate_xs:
                for cy in candidate_ys:
                    if cx + bl > pallet_length + 0.01 or cy + bw > pallet_width + 0.01:
                        continue
                    if _overlaps_any_placed(cx, cy, bl, bw, placed):
                        continue

                    # Score: prefer positions that cross more seams
                    seams_crossed = 0
                    for sx in seam_xs:
                        if cx < sx < cx + bl:
                            seams_crossed += 1
                    for sy in seam_ys:
                        if cy < sy < cy + bw:
                            seams_crossed += 1

                    score = -seams_crossed * 100 + cx + cy
                    if score < best_score:
                        best_score = score
                        best_pos = (cx, cy)
                        best_orient = (bl, bw, rot)

        if best_pos is None or best_orient is None:
            not_placed.append(box)
            continue

        bl, bw, rot = best_orient
        px, py = best_pos

        placed.append(PlacedPalletBox(
            box_index=box.index,
            x=px, y=py, z=current_z,
            length=bl, width=bw, height=box.height,
            layer=layer_index, rotation_deg=rot,
            weight=box.weight,
        ))
        current_weight += box.weight

        # Update free rects
        free_rects = _subtract_from_rects(free_rects, px, py, bl, bw)

    return placed, not_placed


def _overlaps_any_placed(x: float, y: float, l: float, w: float, placed: list[PlacedPalletBox]) -> bool:
    for p in placed:
        if (x < p.x + p.length - 0.01 and x + l > p.x + 0.01 and
            y < p.y + p.width - 0.01 and y + w > p.y + 0.01):
            return True
    return False


def _subtract_from_rects(rects: list[list[float]], bx: float, by: float,
                         bl: float, bw: float) -> list[list[float]]:
    """Remove the placed box area from free rectangles, splitting as needed."""
    new_rects = []
    for rect in rects:
        rx, ry, rw, rh = rect
        # Check overlap
        if bx >= rx + rw or bx + bl <= rx or by >= ry + rh or by + bw <= ry:
            new_rects.append(rect)
            continue
        # Overlaps: generate up to 4 remainders
        # Left
        if bx > rx + 0.5:
            new_rects.append([rx, ry, bx - rx, rh])
        # Right
        if bx + bl < rx + rw - 0.5:
            new_rects.append([bx + bl, ry, rx + rw - (bx + bl), rh])
        # Bottom
        if by > ry + 0.5:
            new_rects.append([rx, ry, rw, by - ry])
        # Top
        if by + bw < ry + rh - 0.5:
            new_rects.append([rx, by + bw, rw, ry + rh - (by + bw)])

    # Deduplicate and remove tiny rects
    filtered = []
    for r in new_rects:
        if r[2] > 1.0 and r[3] > 1.0:
            filtered.append(r)
    return filtered


def _compute_cog_weighted(placed: list[PlacedPalletBox]) -> list[float]:
    if not placed:
        return [0.0, 0.0, 0.0]
    total_weight = sum(b.weight for b in placed)
    if total_weight < 0.01:
        return [0.0, 0.0, 0.0]
    cog_x = sum((b.x + b.length / 2) * b.weight for b in placed) / total_weight
    cog_y = sum((b.y + b.width / 2) * b.weight for b in placed) / total_weight
    cog_z = sum((b.z + b.height / 2) * b.weight for b in placed) / total_weight
    return [round(cog_x, 1), round(cog_y, 1), round(cog_z, 1)]


def _check_stability(cog: list[float], pallet_length: float, pallet_width: float) -> bool:
    margin = 0.25
    return (pallet_length * margin <= cog[0] <= pallet_length * (1 - margin) and
            pallet_width * margin <= cog[1] <= pallet_width * (1 - margin))
