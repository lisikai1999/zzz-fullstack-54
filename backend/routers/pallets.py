from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models import PalletSpec
from schemas import PalletSpecCreate, PalletSpecOut

router = APIRouter(prefix="/api/pallet-specs", tags=["pallet-specs"])


@router.get("", response_model=list[PalletSpecOut])
def list_pallet_specs(db: Session = Depends(get_db)):
    return db.query(PalletSpec).all()


@router.post("", response_model=PalletSpecOut, status_code=201)
def create_pallet_spec(data: PalletSpecCreate, db: Session = Depends(get_db)):
    spec = PalletSpec(**data.model_dump())
    db.add(spec)
    db.commit()
    db.refresh(spec)
    return spec


@router.get("/{spec_id}", response_model=PalletSpecOut)
def get_pallet_spec(spec_id: int, db: Session = Depends(get_db)):
    spec = db.query(PalletSpec).filter(PalletSpec.id == spec_id).first()
    if not spec:
        raise HTTPException(status_code=404, detail="Pallet spec not found")
    return spec


@router.delete("/{spec_id}", status_code=204)
def delete_pallet_spec(spec_id: int, db: Session = Depends(get_db)):
    spec = db.query(PalletSpec).filter(PalletSpec.id == spec_id).first()
    if not spec:
        raise HTTPException(status_code=404, detail="Pallet spec not found")
    db.delete(spec)
    db.commit()
