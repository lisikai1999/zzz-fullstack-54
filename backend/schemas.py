from pydantic import BaseModel
from datetime import datetime


# --- Product ---
class ProductBase(BaseModel):
    name: str
    sku: str
    length: float
    width: float
    height: float
    weight: float
    max_load_capacity: float = 0
    is_fragile: bool = False
    orientation_constraint: str = "any"


class ProductCreate(ProductBase):
    pass


class ProductOut(ProductBase):
    id: int
    created_at: datetime

    model_config = {"from_attributes": True}


# --- BoxType ---
class BoxTypeBase(BaseModel):
    name: str
    inner_length: float
    inner_width: float
    inner_height: float
    max_weight: float
    cost: float


class BoxTypeCreate(BoxTypeBase):
    pass


class BoxTypeOut(BoxTypeBase):
    id: int
    created_at: datetime

    model_config = {"from_attributes": True}


# --- PalletSpec ---
class PalletSpecBase(BaseModel):
    name: str
    length: float
    width: float
    max_stack_height: float
    max_weight: float


class PalletSpecCreate(PalletSpecBase):
    pass


class PalletSpecOut(PalletSpecBase):
    id: int
    created_at: datetime

    model_config = {"from_attributes": True}


# --- Packing ---
class PackingItem(BaseModel):
    product_id: int
    quantity: int = 1


class PackingRequest(BaseModel):
    items: list[PackingItem]
    available_box_ids: list[int] | None = None
    optimize_for: str = "utilization"


class PlacedItem(BaseModel):
    product_id: int
    product_name: str
    position: list[float]
    dimensions: list[float]
    rotation: int
    color: str
    weight: float
    is_fragile: bool


class PackedBox(BaseModel):
    box_type_id: int
    box_name: str
    box_dimensions: list[float]
    items: list[PlacedItem]
    total_weight: float
    utilization_pct: float
    estimated_cost: float


class PackingSolution(BaseModel):
    strategy: str
    boxes: list[PackedBox]
    total_boxes: int
    total_cost: float
    avg_utilization_pct: float
    total_volume_used: float = 0
    total_box_volume: float = 0
    estimated_shipping_cost: float = 0


class PackingResponse(BaseModel):
    solutions: list[PackingSolution]


# --- Palletization ---
class PalletBox(BaseModel):
    length: float
    width: float
    height: float
    weight: float


class PalletizationRequest(BaseModel):
    boxes: list[PalletBox]
    pallet_spec_id: int


class PalletizedBox(BaseModel):
    box_index: int
    position: list[float]
    dimensions: list[float]
    layer: int
    rotation_deg: float


class PalletLayer(BaseModel):
    layer_index: int
    boxes: list[PalletizedBox]
    pattern: str


class PalletizationResponse(BaseModel):
    layers: list[PalletLayer]
    total_height: float
    total_weight: float
    cog: list[float]
    stability_ok: bool
    num_pallets: int
    pallet_dimensions: list[float] = []
