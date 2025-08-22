# api/wishlist.py
from fastapi import APIRouter, Depends, HTTPException, Query, status, Response
from sqlalchemy.orm import Session
import models, schemas
import crud, auth
from core.db import get_db
from typing import List


router = APIRouter()
@router.get("/", response_model=List[schemas.WishlistItem])
def read_all_wishlists(skip: int = 0, limit: int = 1000, db: Session = Depends(get_db)):
    wishlists = crud.get_all_wishlists(db, skip=skip, limit=limit)
    return wishlists

@router.get("/sorted/by-urgency", response_model=List[schemas.WishlistItem])
def get_sorted_by_urgency(db: Session = Depends(get_db)):
    """
    get all wishlist and sorted by our urgency rule
    """
    return crud.get_sorted_wishlist_by_urgency(db=db)

@router.get("/shelter/{shelter_id}", response_model=List[schemas.WishlistItem])
def get_wishlist_for_shelter(shelter_id: int, db: Session = Depends(get_db)):
    """
    get wishlist entry via shelter-id
    """
    wishlist_items = crud.get_wishlist_by_shelter_id(db=db, shelter_id=shelter_id)
    
    if not wishlist_items:
        raise HTTPException(status_code=404, detail=f"Wishlist for shelter ID {shelter_id} not found or is empty")
        
    return wishlist_items

@router.get("/by-item/{item_id}", response_model=List[schemas.WishlistItem])
def get_wishlists_by_item_id(item_id: int, db: Session = Depends(get_db)):
    """
    get wishlist entry via item-id
    """
    wishlist_entries = crud.get_wishlist_by_item_id(db=db, item_id=item_id)
    return wishlist_entries

@router.get("/search/by-name", response_model=List[schemas.WishlistItem])
def search_items_by_name(name: str = Query(..., min_length=1), db: Session = Depends(get_db)):
    """
    get wishlist via item name (support case-insensitive LIKE search)。
    """
    return crud.search_wishlist_by_item_name(db=db, item_name=name)

@router.get("/search/by-category", response_model=List[schemas.WishlistItem])
def search_items_by_category(category: str, db: Session = Depends(get_db)):
    """
    get wishlist via item category
    """
    return crud.search_wishlist_by_item_category(db=db, category=category)

@router.get("/by-area/id/{area_id}", response_model=List[schemas.WishlistItem])
def get_wishlist_by_area_id(area_id: int, db: Session = Depends(get_db)):
    """
    get wishlist via area id
    """
    return crud.get_wishlist_by_area(db=db, area_id=area_id)

@router.get("/by-area/name", response_model=List[schemas.WishlistItem])
def get_wishlist_by_area_name(name: str, db: Session = Depends(get_db)):
    """
    get wishlist via area name
    """
    return crud.get_wishlist_by_area(db=db, area_name=name)

@router.get("/search/by-priority", response_model=List[schemas.WishlistItem])
def search_by_priority(priority: int = Query(..., ge=1, le=3), db: Session = Depends(get_db)):
    """
    get wishlist via priority (1=high, 3=low)
    """
    return crud.search_wishlist_by_priority(db=db, priority=priority)




@router.post("/shelter/{shelter_id}", response_model=schemas.WishlistItem, status_code=status.HTTP_201_CREATED)
def create_item_for_shelter(shelter_id: int, item: schemas.WishlistItemCreate, db: Session = Depends(get_db)):
    """
    create a wishlist entry for sheler(id)
    """
    # Check if already existed
    existing_item = db.query(models.Wishlist).filter(
        models.Wishlist.shelter_id == shelter_id,
        models.Wishlist.item_id == item.item_id
    ).first()
    
    if existing_item:
        raise HTTPException(status_code=409, detail="This item already exists in the shelter's wishlist.")
        
    return crud.create_wishlist_entry(db=db, shelter_id=shelter_id, item=item)

@router.post("/", response_model=schemas.WishlistItem, status_code=status.HTTP_201_CREATED)
def create_item_for_wishlist(
    item: schemas.WishlistItemCreate, 
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """
    create a wishlist entry for current shelter
    """
    shelter_id = current_user.shelter_id
    return crud.create_wishlist_entry(db=db, shelter_id=shelter_id, item=item)


@router.put("/{wishlist_id}", response_model=schemas.WishlistItem)
def update_item_on_wishlist(
    wishlist_id: int, 
    item_update: schemas.WishlistItemUpdate, 
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    """
    update a wishlist entry (we assume that the user is only able to update its own shelter)
    """
    
    db_entry = crud.get_wishlist_by_id(db=db, id=wishlist_id)
    if db_entry is None:
        raise HTTPException(status_code=404, detail="Wishlist entry not found")
        
    # security check HERE
    if db_entry.shelter_id != current_user.shelter_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to update this wishlist item")
        
    return crud.update_wishlist_entry(db=db, wishlist_id=wishlist_id, item_update=item_update)

@router.delete("/{wishlist_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_item_from_wishlist(
    wishlist_id: int,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    """
    delete a wishlist entry (we assume that the user is only able to update its own shelter)
    """
    db_entry_to_delete = crud.get_wishlist_by_id(db=db, id=wishlist_id)
    
    if db_entry_to_delete  is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Wishlist item not found")
        
    # security check HERE
    if db_entry_to_delete .shelter_id != current_user.shelter_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to delete this wishlist item")
        
    crud.delete_wishlist_entry(db=db, wishlist_id=wishlist_id)
    
    # Return 204 No Content
    return Response(status_code=status.HTTP_204_NO_CONTENT)