from sqlalchemy import Column, Integer, String, Float
from app.database import Base

class Address(Base):
    __tablename__ = "addresses"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    street = Column(String)
    city = Column(String, index=True)
    state = Column(String)
    country = Column(String)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
