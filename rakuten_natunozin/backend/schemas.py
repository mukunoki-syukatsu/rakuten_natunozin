# schemas.py
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional

# Schemas Here

class WishlistItem(BaseModel):
    id: int
    shelter_id: int
    item_id: int
    needed_quantity: int
    received_quantity: int
    priority: int
    user_note: str | None = None # None is allowed
    created_at: datetime
    last_updated_at: datetime

    class Config:
        from_attributes = True

class WishlistItemCreate(BaseModel):
    item_id: int
    needed_quantity: int = Field(default=1, gt=0, description="> 0")
    priority: int = Field(default=3, ge=1, le=3)
    user_note: str | None = None

class WishlistItemUpdate(BaseModel):
    needed_quantity: Optional[int] = Field(default=None, gt=0)
    received_quantity: Optional[int] = Field(default=None, ge=0)
    priority: Optional[int] = Field(default=None, ge=1, le=3)
    user_note: Optional[str] | None = None

# Area用の公開スキーマを新規作成
class AreaPublic(BaseModel):
    id: int
    name: str

    class Config:
        from_attributes = True

# APIで受け渡しするデータの基本形
class ShelterBase(BaseModel):
    id: int
    name: str
    address: str
    area_id: int

    class Config:
        from_attributes = True

# APIから返す公開用データ
class ShelterPublic(ShelterBase):
    id: int
    # 変更点：AreaPublicスキーマをネストしてarea情報を含める
    area: AreaPublic

# # --- 新規追加 ---
# # Areaを作成するためのスキーマ (POSTリクエスト用)
# class AreaCreate(BaseModel):
#     name: str

# # 避難所を作成するためのスキーマ (POSTリクエスト用)
# class ShelterCreate(ShelterBase):
#     area_id: int
class Item(BaseModel):
    id: int
    name: str
    category: str | None = None
    rakuten_search_url: str

    class Config:
        from_attributes = True
        
class ItemName(BaseModel):
    name: str

class ItemCategory(BaseModel):
    category: str
    class Config:
        from_attributes = True

class User(BaseModel):
    id: int
    username: str
    shelter_id: int

    class Config:
        from_attributes = True

class UserCreate(BaseModel):
    username: str
    password: str
    shelter_id: int

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: str | None = None
