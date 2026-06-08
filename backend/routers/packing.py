from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models import Product, BoxType
from schemas import PackingRequest, PackingResponse, PackingSolution, PackedBox, PlacedItem
from algorithms.bin_packer import pack_order, BoxSpec
from algorithms.extreme_point import ItemToPack

router = APIRouter(prefix="/api", tags=["packing"])


@router.post("/pack", response_model=PackingResponse)
def run_packing(request: PackingRequest, db: Session = Depends(get_db)):
    items_to_pack: list[ItemToPack] = []
    item_index = 0

    for packing_item in request.items:
        product = db.query(Product).filter(Product.id == packing_item.product_id).first()
        if not product:
            raise HTTPException(status_code=404, detail=f"Product {packing_item.product_id} not found")

        for _ in range(packing_item.quantity):
            items_to_pack.append(ItemToPack(
                index=item_index,
                length=product.length,
                width=product.width,
                height=product.height,
                weight=product.weight,
                is_fragile=product.is_fragile,
                orientation_constraint=product.orientation_constraint,
                product_id=product.id,
                product_name=product.name,
                max_load_capacity=product.max_load_capacity or 0,
            ))
            item_index += 1

    if not items_to_pack:
        raise HTTPException(status_code=400, detail="No items to pack")

    if request.available_box_ids:
        box_types = db.query(BoxType).filter(BoxType.id.in_(request.available_box_ids)).all()
    else:
        box_types = db.query(BoxType).all()

    if not box_types:
        raise HTTPException(status_code=400, detail="No box types available")

    box_specs = [
        BoxSpec(
            id=bt.id, name=bt.name,
            inner_length=bt.inner_length, inner_width=bt.inner_width,
            inner_height=bt.inner_height, max_weight=bt.max_weight, cost=bt.cost,
        )
        for bt in box_types
    ]

    solutions = pack_order(items_to_pack, box_specs, request.optimize_for)

    if not solutions:
        raise HTTPException(status_code=422, detail="Could not find a packing solution")

    response_solutions = []
    for sol in solutions:
        boxes = [
            PackedBox(
                box_type_id=b["box_type_id"],
                box_name=b["box_name"],
                box_dimensions=b["box_dimensions"],
                items=[PlacedItem(**item) for item in b["items"]],
                total_weight=b["total_weight"],
                utilization_pct=b["utilization_pct"],
                estimated_cost=b["estimated_cost"],
            )
            for b in sol["boxes"]
        ]
        response_solutions.append(PackingSolution(
            strategy=sol["strategy"],
            boxes=boxes,
            total_boxes=sol["total_boxes"],
            total_cost=sol["total_cost"],
            avg_utilization_pct=sol["avg_utilization_pct"],
            total_volume_used=sol.get("total_volume_used", 0),
            total_box_volume=sol.get("total_box_volume", 0),
            estimated_shipping_cost=sol.get("estimated_shipping_cost", 0),
        ))

    return PackingResponse(solutions=response_solutions)
