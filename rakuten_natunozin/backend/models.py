# models.py
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from core.db import Base 
from pydantic import BaseModel

# Table Model Here

class Area(Base):
    __tablename__ = 'areas'
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)
    
    shelters = relationship("Shelter", back_populates="area")

class Shelter(Base):
    __tablename__ = 'shelters'
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    address = Column(Text)
    area_id = Column(Integer, ForeignKey('areas.id'), nullable=False)
    created_at = Column(DateTime)
    
    area = relationship("Area", back_populates="shelters")
    wishlist_items = relationship("Wishlist", back_populates="shelter")
    users = relationship("User", back_populates="shelter")

class Item(Base):
    __tablename__ = 'items'
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), unique=True, nullable=False)
    category = Column(String(100))
    rakuten_search_url = Column(Text, nullable=False)

    wishlist_entries = relationship("Wishlist", back_populates="item")

class Wishlist(Base):
    __tablename__ = 'wishlist'
    id = Column(Integer, primary_key=True, index=True)
    shelter_id = Column(Integer, ForeignKey('shelters.id'), nullable=False)
    item_id = Column(Integer, ForeignKey('items.id'), nullable=False)
    needed_quantity = Column(Integer, nullable=False)
    received_quantity = Column(Integer, default=0, nullable=False)
    priority = Column(Integer, default=3, nullable=False)
    user_note = Column(Text, nullable=True)
    created_at = Column(DateTime)
    last_updated_at = Column(DateTime)
    
    shelter = relationship("Shelter", back_populates="wishlist_items")
    item = relationship("Item", back_populates="wishlist_entries")

class User(Base):
    __tablename__ = 'shelter_users'
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    shelter_id = Column(Integer, ForeignKey('shelters.id'), nullable=False)

    shelter = relationship("Shelter", back_populates="users")

# # 追加
# class Supporter(Base):
#     __tablename__ = "supporters"
#     id = Column(Integer, primary_key=True)
#     username = Column(String(100), nullable=False, unique=True)
#     hashed_password = Column(String(255), nullable=False)