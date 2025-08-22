# api/shelter.py
from fastapi import APIRouter, Depends, HTTPException, Query, status, Response
from sqlalchemy.orm import Session
import models, schemas
import crud
from core.db import get_db
from typing import List

router = APIRouter()

# 単一の避難所を取得するエンドポイント
@router.get("/shelters/{shelter_id}", response_model=schemas.ShelterPublic)
def read_shelter(shelter_id: int, db: Session = Depends(get_db)):
    db_shelter = crud.get_shelter(db=db, shelter_id=shelter_id) # crudのshelter用関数を呼ぶ
    if db_shelter is None:
        raise HTTPException(status_code=404, detail="Shelter not found")
    return db_shelter

# addressから部分検索で避難所リストを取得するエンドポイント
@router.get("/shelters/address/{address:path}", response_model=List[schemas.ShelterPublic])
def search_shelters_by_address(address: str, db: Session = Depends(get_db)):
    db_shelters = crud.get_shelters_by_address_partial(db=db, address=address)
    if not db_shelters:
        raise HTTPException(status_code=404, detail="No shelters found for this address")
    return db_shelters

# 全ての避難所を取得するエンドポイント
@router.get("/shelters/", response_model=List[schemas.ShelterBase])
def read_all_shelters(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    db_shelters = crud.get_all_shelters(db, skip=skip, limit=limit)
    # ユーザーが一人もいない場合は空リスト[]を返すのが一般的なので、エラー処理は不要な場合も
    # if not db_shelters:
    #     raise HTTPException(status_code=404, detail="Shelters not found")
    return db_shelters

# 避難所名で部分検索を行うエンドポイント
@router.get("/shelters/place/{shelter_name}", response_model=List[schemas.ShelterPublic])
def search_shelters_by_name(shelter_name: str, db: Session = Depends(get_db)):
    db_shelters = crud.get_shelters_by_name_partial(db=db, name=shelter_name)
    if not db_shelters:
        raise HTTPException(status_code=404, detail="No shelters found with that name")
    return db_shelters

# # 新しいエリアを作成するPOSTエンドポイント
# @router.post("/areas/", response_model=schemas.AreaPublic)
# def create_area(area: schemas.AreaCreate, db: Session = Depends(get_db)):
#     # 同じ名前のエリアがすでに存在するかを確認
#     db_area = db.query(models.Area).filter(models.Area.name == area.name).first()
#     if db_area:
#         raise HTTPException(status_code=400, detail="Area already exists")
    
#     # crud関数を呼び出してデータベースに登録
#     return crud.create_area(db=db, area=area)

# # 避難所を作成するPOSTエンドポイント
# @router.post("/shelters/", response_model=schemas.ShelterPublic)
# def create_shelter(shelter: schemas.ShelterCreate, db: Session = Depends(get_db)):
#     # area_idが存在するかを確認
#     area = db.query(models.Area).filter(models.Area.id == shelter.area_id).first()
#     if not area:
#         raise HTTPException(status_code=404, detail=f"Area with id {shelter.area_id} not found")
        
#     # crud関数を呼び出してデータベースに登録
#     created_shelter = crud.create_shelter(db=db, shelter=shelter)
    
#     # Area情報を含めて返すために、再度joinedloadでクエリし直す
#     return db.query(models.Shelter).options(joinedload(models.Shelter.area)).filter(models.Shelter.id == created_shelter.id).first()