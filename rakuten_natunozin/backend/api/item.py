# api/items.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

import schemas
import crud
from core.db import get_db

router = APIRouter()

@router.get("/", response_model=List[schemas.Item])
def read_items(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    items = crud.get_items(db, skip=skip, limit=limit)
    return items

@router.get("/{item_id}/name", response_model=schemas.ItemName)
def get_item_name(item_id: int, db: Session = Depends(get_db)):
    """
    get item name via id
    """
    db_item = crud.get_item_by_id(db=db, item_id=item_id)
    if db_item is None:
        raise HTTPException(status_code=404, detail="Item not found")
    return {"name": db_item.name}

@router.get("/{item_id}/category", response_model=schemas.ItemCategory)
def get_item_category(item_id: int, db: Session = Depends(get_db)):
    """
    get item category via id。
    """
    db_item = crud.get_item_by_id(db=db, item_id=item_id)

    if db_item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")
    return db_item