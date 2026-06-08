from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models import BoxType
from schemas import BoxTypeCreate, BoxTypeOut

router = APIRouter(prefix="/api/box-types", tags=["box-types"])


@router.get("", response_model=list[BoxTypeOut])
def list_box_types(db: Session = Depends(get_db)):
    return db.query(BoxType).all()


@router.post("", response_model=BoxTypeOut, status_code=201)
def create_box_type(data: BoxTypeCreate, db: Session = Depends(get_db)):
    box_type = BoxType(**data.model_dump())
    db.add(box_type)
    db.commit()
    db.refresh(box_type)
    return box_type


@router.get("/{box_id}", response_model=BoxTypeOut)
def get_box_type(box_id: int, db: Session = Depends(get_db)):
    box_type = db.query(BoxType).filter(BoxType.id == box_id).first()
    if not box_type:
        raise HTTPException(status_code=404, detail="Box type not found")
    return box_type


@router.put("/{box_id}", response_model=BoxTypeOut)
def update_box_type(box_id: int, data: BoxTypeCreate, db: Session = Depends(get_db)):
    box_type = db.query(BoxType).filter(BoxType.id == box_id).first()
    if not box_type:
        raise HTTPException(status_code=404, detail="Box type not found")
    for key, value in data.model_dump().items():
        setattr(box_type, key, value)
    db.commit()
    db.refresh(box_type)
    return box_type


@router.delete("/{box_id}", status_code=204)
def delete_box_type(box_id: int, db: Session = Depends(get_db)):
    box_type = db.query(BoxType).filter(BoxType.id == box_id).first()
    if not box_type:
        raise HTTPException(status_code=404, detail="Box type not found")
    db.delete(box_type)
    db.commit()
