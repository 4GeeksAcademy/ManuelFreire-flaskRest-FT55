from typing import List
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import String, Boolean, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

db = SQLAlchemy()

class Users(db.Model):
    id: Mapped[int] = mapped_column(primary_key=True)
    firstname: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    lastname: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    email: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    password: Mapped[str] = mapped_column(nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean(), nullable=False)

    favoriteplanets: Mapped[List["FavoritePlanets"]] = relationship(back_populates="user")
    favoritecharacters: Mapped[List["FavoritePeoples"]] = relationship(back_populates="user")

    def serialize(self):
        return {
            "id": self.id,
            "firstname": self.firstname,
            "lastname": self.lastname,
            "email": self.email,
        }

class Peoples(db.Model):
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    gender: Mapped[str] = mapped_column(String(120), nullable=False)
    height: Mapped[int] = mapped_column(nullable=False)
    hair_color: Mapped[str] = mapped_column(String(120), nullable=False)
    eye_color: Mapped[str] = mapped_column(String(120), nullable=False)
    mass: Mapped[str] = mapped_column(String(120), nullable=False)
    birth_year: Mapped[str] = mapped_column(String(120), nullable=False)

    favoritepeoples: Mapped[List["FavoritePeoples"]] = relationship(back_populates="people", cascade="all, delete")

    def serialize(self):
        return {
            "id": self.id,
            "name": self.name,
            "gender": self.gender,
            "height": self.height,
            "hair_color": self.hair_color,
            "eye_color": self.eye_color,
            "mass": self.mass,
            "birth_year": self.birth_year,
        }
    
class Planets(db.Model):
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    rotation:  Mapped[int] = mapped_column(nullable=False)
    gravity: Mapped[str] = mapped_column(String(120), nullable=False)
    diameter: Mapped[int] = mapped_column(nullable=False)
    terrain: Mapped[str] = mapped_column(String(120), nullable=False)
    climate: Mapped[str] = mapped_column(String(120), nullable=False)

    favoriteplanets: Mapped[List["FavoritePlanets"]] = relationship(back_populates="planet", cascade="all, delete")

    def serialize(self):
        return {
            "id": self.id,
            "name": self.name,
            "rotation": self.rotation,
            "gravity": self.gravity,
            "diameter": self.diameter,
            "terrain": self.terrain,
            "climate": self.climate,
        }

class FavoritePlanets(db.Model):
    id: Mapped[int] = mapped_column(primary_key=True)
    
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    user: Mapped["Users"] = relationship(back_populates="favoriteplanets")
    
    planet_id: Mapped[int] = mapped_column(ForeignKey("planets.id", ondelete="CASCADE"))
    planet: Mapped["Planets"] = relationship(back_populates="favoriteplanets")
   
    reason: Mapped[str] = mapped_column(String(255), nullable=False) 
    rating: Mapped[int] = mapped_column(Integer, nullable=False) 

    def serialize(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "planet_id": self.planet_id,
            "reason": self.reason, 
            "rating": self.rating, 
        }


class FavoritePeoples(db.Model):
    id: Mapped[int] = mapped_column(primary_key=True)
    
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    user: Mapped["Users"] = relationship(back_populates="favoritecharacters")
    
    people_id: Mapped[int] = mapped_column(ForeignKey("peoples.id", ondelete="CASCADE"))
    people: Mapped["Peoples"] = relationship(back_populates="favoritepeoples")

    reason: Mapped[str] = mapped_column(String(255), nullable=False) 
    rating: Mapped[int] = mapped_column(Integer, nullable=False) 

    def serialize(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "people_id": self.people_id,
            "reason": self.reason,
        }