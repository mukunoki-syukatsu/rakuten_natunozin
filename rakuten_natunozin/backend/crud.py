# crud.py
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, case, Float
from datetime import datetime, timedelta
import models
import schemas 
import auth

# --- Wishlist CRUD ---
def get_all_wishlists(db: Session, skip: int = 0, limit: int = 1000):
    return db.query(models.Wishlist).offset(skip).limit(limit).all()

def get_wishlist_by_id(db: Session, id: int):
    """
    get wishlist via maintainance id
    """
    return db.query(models.Wishlist).filter(models.Wishlist.id == id).first()

def get_wishlist_by_shelter_id(db: Session, shelter_id: int):
    """
    get wishlist via shelter id
    """
    return db.query(models.Wishlist).filter(models.Wishlist.shelter_id == shelter_id).all()

def get_wishlist_by_item_id(db: Session, item_id: int):
    """
    get wishlist via item id
    """
    return db.query(models.Wishlist).filter(models.Wishlist.item_id == item_id).all()

def search_wishlist_by_item_name(db: Session, item_name: str):
    """
    get wishlist via item name (support case-insensitive LIKE search)
    """
    search_query = f"%{item_name}%"
    return db.query(models.Wishlist).join(models.Item).filter(models.Item.name.ilike(search_query)).all()

def search_wishlist_by_item_category(db: Session, category: str):
    """
    get wishlist via item category
    """
    return db.query(models.Wishlist).join(models.Item).filter(models.Item.category == category).all()

def get_wishlist_by_area(db: Session, area_id: int = None, area_name: str = None):
    """
    get wishlist via area info
    """
    query = db.query(models.Wishlist).join(models.Shelter).join(models.Area)
    if area_id:
        query = query.filter(models.Area.id == area_id)
    if area_name:
        query = query.filter(models.Area.name == area_name)
    return query.all()

def search_wishlist_by_priority(db: Session, priority: int):
    """
    get wishlist via priority (1=high, 3=low)
    """
    return db.query(models.Wishlist).filter(models.Wishlist.priority == priority).all()

def get_sorted_wishlist_by_urgency(db: Session):
    """
    get all wishlist, sort by urgency rule.
    """
    # Urgency Rule
    # 1. received/needed rate
    fulfillment_ratio = case(
        (models.Wishlist.needed_quantity > 0, models.Wishlist.received_quantity / models.Wishlist.needed_quantity),
        else_=1.0
    ).cast(Float)

    # 2. update time
    # How long hasn't it be updaed?
    days_since_update = func.extract('epoch', func.now() - models.Wishlist.last_updated_at) / (3600 * 24)
    
    return db.query(models.Wishlist).order_by(
        fulfillment_ratio.asc(),
        days_since_update.desc(),
        models.Wishlist.priority.asc()
    ).all()

def create_wishlist_entry(db: Session, shelter_id: int, item: schemas.WishlistItemCreate):
    """
    create a new wishlit entry
    """
    # From Pydantic to SQLAlchemy
    db_item = models.Wishlist(
        **item.model_dump(),
        shelter_id=shelter_id,
        created_at=datetime.now(),
        last_updated_at=datetime.now()
    )
    db.add(db_item)
    db.commit()
    db.refresh(db_item) # refresh to get id
    return db_item

def update_wishlist_entry(db: Session, wishlist_id: int, item_update: schemas.WishlistItemUpdate):
    """
    update a new wishlist entry
    """
    db_item = db.query(models.Wishlist).filter(models.Wishlist.id == wishlist_id).first()
    
    if db_item:
        update_data = item_update.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_item, key, value)
        
        db_item.last_updated_at = datetime.now()
        
        db.commit()
        db.refresh(db_item)
        
    return db_item

def delete_wishlist_entry(db: Session, wishlist_id: int):
    """
    delete a new wishlist entry
    """
    db_item = db.query(models.Wishlist).filter(models.Wishlist.id == wishlist_id).first()
    
    if db_item:
        db.delete(db_item)
        db.commit()
    
    return db_item

# --- Shelter CRUD ---
# idから単一の避難所を取得する関数
def get_shelter(db: Session, shelter_id: int):
    # 変更点：options(joinedload(...)) でAreaモデルをJOINして取得
    return db.query(models.Shelter).options(joinedload(models.Shelter.area)).filter(models.Shelter.id == shelter_id).first()


# 全ての避難所を取得する関数
def get_all_shelters(db: Session, skip: int = 0, limit: int = 100):
    # 変更点：options(joinedload(...)) でAreaモデルをJOINして取得
    return db.query(models.Shelter).offset(skip).limit(limit).all()


def get_shelters_by_address_partial(db: Session, address: str):
    search_pattern = f"%{address}%"
    return db.query(models.Shelter).options(joinedload(models.Shelter.area)).filter(models.Shelter.address.like(search_pattern)).all()

# 避難所名で部分検索を行う関数を追加
def get_shelters_by_name_partial(db: Session, name: str):
    search_pattern = f"%{name}%"
    return db.query(models.Shelter).options(joinedload(models.Shelter.area)).filter(models.Shelter.name.like(search_pattern)).all()

# # 新しいエリアをデータベースに追加する関数
# def create_area(db: Session, area: schemas.AreaCreate):
#     db_area = models.Area(name=area.name)
#     db.add(db_area)
#     db.commit()
#     db.refresh(db_area)
#     return db_area

# # 新しい避難所をデータベースに追加する関数
# def create_shelter(db: Session, shelter: schemas.ShelterCreate):
#     # ShelterCreateスキーマからモデルのインスタンスを作成
#     db_shelter = models.Shelter(name=shelter.name, address=shelter.address, area_id=shelter.area_id)
    
#     # データベースセッションに追加
#     db.add(db_shelter)
#     db.commit()
#     db.refresh(db_shelter)
#     return db_shelter

# --- Item CRUD ---
def get_items(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Item).offset(skip).limit(limit).all()

def get_item_by_id(db: Session, item_id: int):
    return db.query(models.Item).filter(models.Item.id == item_id).first()

# --- User(shelter-side) CRUD ---
def get_user_by_id(db: Session, user_id: int):
    return db.query(models.User).filter(models.User.id == user_id).first()

def get_user_by_username(db: Session, username: str):
    return db.query(models.User).filter(models.User.username == username).first()

def get_users(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.User).offset(skip).limit(limit).all()

def create_user(db: Session, user: schemas.UserCreate):
    # hash the pw
    hashed_password = auth.get_password_hash(user.password)
    db_user = models.User(
        username=user.username, 
        hashed_password=hashed_password, 
        shelter_id=user.shelter_id
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user