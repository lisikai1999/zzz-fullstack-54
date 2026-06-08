from dataclasses import dataclass, field
from algorithms.constraints import (
    Placement, check_support, check_weight_stacking,
    check_no_overlap, check_load_capacity, check_center_of_gravity,
)
from algorithms.scoring import score_placement
from algorithms.rotations import get_orientations, get_rotation_index


@dataclass
class ExtremePoint:
    x: float
    y: float
    z: float
    res_x: float
    res_y: float
    res_z: float


@dataclass
class ItemToPack:
    index: int
    length: float
    width: float
    height: float
    weight: float
    is_fragile: bool
    orientation_constraint: str
    product_id: int = 0
    product_name: str = ""
    max_load_capacity: float = 0


@dataclass
class PackResult:
    placements: list[Placement] = field(default_factory=list)
    unpacked: list[ItemToPack] = field(default_factory=list)
    utilization: float = 0.0


class ExtremePointPacker:
    def __init__(self, box_length: float, box_width: float, box_height: float, max_weight: float):
        self.box_length = box_length
        self.box_width = box_width
        self.box_height = box_height
        self.max_weight = max_weight
        self.placements: list[Placement] = []
        self.extreme_points: list[ExtremePoint] = [
            ExtremePoint(0, 0, 0, box_length, box_width, box_height)
        ]
        self.current_weight = 0.0

    @property
    def box_dims(self) -> tuple[float, float, float]:
        return (self.box_length, self.box_width, self.box_height)

    def pack(self, items: list[ItemToPack]) -> PackResult:
        sorted_items = self._sort_items(items)
        unpacked = []

        for item in sorted_items:
            placed = self._place_item(item)
            if not placed:
                unpacked.append(item)

        volume_used = sum(p.length * p.width * p.height for p in self.placements)
        box_volume = self.box_length * self.box_width * self.box_height
        utilization = (volume_used / box_volume * 100) if box_volume > 0 else 0

        return PackResult(
            placements=list(self.placements),
            unpacked=unpacked,
            utilization=utilization,
        )

    def _sort_items(self, items: list[ItemToPack]) -> list[ItemToPack]:
        non_fragile = [i for i in items if not i.is_fragile]
        fragile = [i for i in items if i.is_fragile]
        # Sort by volume descending (larger items first for better packing)
        # then by weight descending within same size class
        non_fragile.sort(key=lambda i: (i.length * i.width * i.height, i.weight), reverse=True)
        fragile.sort(key=lambda i: (i.length * i.width * i.height, i.weight), reverse=True)
        return non_fragile + fragile

    def _place_item(self, item: ItemToPack) -> bool:
        if self.current_weight + item.weight > self.max_weight:
            return False

        orientations = get_orientations(item.length, item.width, item.height, item.orientation_constraint)

        best_score = float('inf')
        best_ep_idx = -1
        best_orientation = None

        for ep_idx, ep in enumerate(self.extreme_points):
            for orientation in orientations:
                ol, ow, oh = orientation
                if ol > ep.res_x + 0.01 or ow > ep.res_y + 0.01 or oh > ep.res_z + 0.01:
                    continue
                if ep.x + ol > self.box_length + 0.01:
                    continue
                if ep.y + ow > self.box_width + 0.01:
                    continue
                if ep.z + oh > self.box_height + 0.01:
                    continue

                if not check_no_overlap(ep.x, ep.y, ep.z, ol, ow, oh, self.placements):
                    continue
                if not check_support(ep.x, ep.y, ep.z, ol, ow, self.placements):
                    continue
                if not check_weight_stacking(ep.x, ep.y, ep.z, ol, ow, self.placements):
                    continue
                if not check_load_capacity(ep.x, ep.y, ep.z, ol, ow, item.weight, self.placements):
                    continue

                # Real-time CoG check: simulate placing and validate CoG
                candidate = Placement(
                    item_index=item.index,
                    x=ep.x, y=ep.y, z=ep.z,
                    length=ol, width=ow, height=oh,
                    weight=item.weight,
                    is_fragile=item.is_fragile,
                    max_load_capacity=item.max_load_capacity,
                )
                if not check_center_of_gravity(self.placements, self.box_dims, candidate):
                    continue

                s = score_placement(ep.x, ep.y, ep.z, orientation, self.placements, self.box_dims, item.weight, item.is_fragile)
                if s < best_score:
                    best_score = s
                    best_ep_idx = ep_idx
                    best_orientation = orientation

        if best_orientation is None:
            return False

        ep = self.extreme_points[best_ep_idx]
        ol, ow, oh = best_orientation

        placement = Placement(
            item_index=item.index,
            x=ep.x, y=ep.y, z=ep.z,
            length=ol, width=ow, height=oh,
            weight=item.weight,
            is_fragile=item.is_fragile,
            max_load_capacity=item.max_load_capacity,
        )
        self.placements.append(placement)
        self.current_weight += item.weight
        self._update_extreme_points(placement)
        return True

    def _update_extreme_points(self, p: Placement):
        new_eps = [
            ExtremePoint(p.x + p.length, p.y, p.z, 0, 0, 0),
            ExtremePoint(p.x, p.y + p.width, p.z, 0, 0, 0),
            ExtremePoint(p.x, p.y, p.z + p.height, 0, 0, 0),
        ]

        self.extreme_points = [
            ep for ep in self.extreme_points
            if not self._point_inside(ep, p)
        ]

        for ep in new_eps:
            if (0 <= ep.x <= self.box_length and
                0 <= ep.y <= self.box_width and
                0 <= ep.z <= self.box_height):
                self._compute_residual(ep)
                if ep.res_x > 0.01 and ep.res_y > 0.01 and ep.res_z > 0.01:
                    if not self._is_dominated(ep):
                        self.extreme_points.append(ep)

        self._prune_dominated()

    def _compute_residual(self, ep: ExtremePoint):
        ep.res_x = self.box_length - ep.x
        ep.res_y = self.box_width - ep.y
        ep.res_z = self.box_height - ep.z

        for p in self.placements:
            if p.y < ep.y + ep.res_y and p.y + p.width > ep.y and p.z < ep.z + ep.res_z and p.z + p.height > ep.z:
                if p.x > ep.x:
                    ep.res_x = min(ep.res_x, p.x - ep.x)
            if p.x < ep.x + ep.res_x and p.x + p.length > ep.x and p.z < ep.z + ep.res_z and p.z + p.height > ep.z:
                if p.y > ep.y:
                    ep.res_y = min(ep.res_y, p.y - ep.y)
            if p.x < ep.x + ep.res_x and p.x + p.length > ep.x and p.y < ep.y + ep.res_y and p.y + p.width > ep.y:
                if p.z > ep.z:
                    ep.res_z = min(ep.res_z, p.z - ep.z)

    def _point_inside(self, ep: ExtremePoint, p: Placement) -> bool:
        return (p.x <= ep.x < p.x + p.length and
                p.y <= ep.y < p.y + p.width and
                p.z <= ep.z < p.z + p.height)

    def _is_dominated(self, candidate: ExtremePoint) -> bool:
        for ep in self.extreme_points:
            if (ep.x <= candidate.x and ep.y <= candidate.y and ep.z <= candidate.z and
                ep.res_x >= candidate.res_x and ep.res_y >= candidate.res_y and ep.res_z >= candidate.res_z and
                (ep.x, ep.y, ep.z) != (candidate.x, candidate.y, candidate.z)):
                return True
        return False

    def _prune_dominated(self):
        kept = []
        for i, ep in enumerate(self.extreme_points):
            dominated = False
            for j, other in enumerate(self.extreme_points):
                if i == j:
                    continue
                if (other.x <= ep.x and other.y <= ep.y and other.z <= ep.z and
                    other.res_x >= ep.res_x and other.res_y >= ep.res_y and other.res_z >= ep.res_z and
                    (other.x, other.y, other.z) != (ep.x, ep.y, ep.z)):
                    dominated = True
                    break
            if not dominated:
                kept.append(ep)
        self.extreme_points = kept
