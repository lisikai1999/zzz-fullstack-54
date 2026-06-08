from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models import PalletSpec
from schemas import (
    PalletizationRequest, PalletizationResponse,
    PalletLayer, PalletizedBox,
)
from algorithms.palletizer import palletize, PalletBoxInput

router = APIRouter(prefix="/api", tags=["palletization"])


@router.post("/palletize", response_model=PalletizationResponse)
def run_palletization(request: PalletizationRequest, db: Session = Depends(get_db)):
    pallet = db.query(PalletSpec).filter(PalletSpec.id == request.pallet_spec_id).first()
    if not pallet:
        raise HTTPException(status_code=404, detail="Pallet spec not found")

    box_inputs = [
        PalletBoxInput(
            index=i,
            length=b.length,
            width=b.width,
            height=b.height,
            weight=b.weight,
        )
        for i, b in enumerate(request.boxes)
    ]

    result = palletize(
        box_inputs,
        pallet.length, pallet.width,
        pallet.max_stack_height, pallet.max_weight,
    )

    layers = [
        PalletLayer(
            layer_index=layer["layer_index"],
            boxes=[PalletizedBox(**b) for b in layer["boxes"]],
            pattern=layer["pattern"],
        )
        for layer in result["layers"]
    ]

    return PalletizationResponse(
        layers=layers,
        total_height=result["total_height"],
        total_weight=result["total_weight"],
        cog=result["cog"],
        stability_ok=result["stability_ok"],
        num_pallets=result["num_pallets"],
        pallet_dimensions=[pallet.length, pallet.width, pallet.max_stack_height],
    )
