from sqlalchemy.orm import Session
from sqlalchemy import func
from app import models, schemas
import logging

logger = logging.getLogger(__name__)

def get_address(db: Session, address_id: int):
    return db.query(models.Address).filter(models.Address.id == address_id).first()

def get_addresses(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Address).offset(skip).limit(limit).all()

def create_address(db: Session, address: schemas.AddressCreate):
    db_address = models.Address(**address.model_dump())
    db.add(db_address)
    db.commit()
    db.refresh(db_address)
    logger.info(f"Created new address with ID: {db_address.id}")
    return db_address

def update_address(db: Session, address_id: int, address_update: schemas.AddressUpdate):
    db_address = get_address(db, address_id)
    if db_address:
        update_data = address_update.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_address, key, value)
        db.commit()
        db.refresh(db_address)
        logger.info(f"Updated address with ID: {address_id}")
    return db_address

def delete_address(db: Session, address_id: int):
    db_address = get_address(db, address_id)
    if db_address:
        db.delete(db_address)
        db.commit()
        logger.info(f"Deleted address with ID: {address_id}")
    return db_address

def get_addresses_within_distance(db: Session, lat: float, lon: float, max_distance_km: float):
    # Calculate difference using the custom 'haversine' function registered in the DB
    distance_col = func.haversine(models.Address.latitude, models.Address.longitude, lat, lon).label("distance_km")
    
    # Query returns tuples of (Address_Object, distance_km)
    results = db.query(models.Address, distance_col).filter(distance_col <= max_distance_km).all()
    
    # Map the results to a structured list that matches schemas.AddressDistanceResponse
    # Since Address is an SQLAlchemy model, we can extract its dict, update it, and return.
    proximate_addresses = []
    for address, distance in results:
        addr_dict = {
            "id": address.id,
            "name": address.name,
            "street": address.street,
            "city": address.city,
            "state": address.state,
            "country": address.country,
            "latitude": address.latitude,
            "longitude": address.longitude,
            "distance_km": distance
        }
        proximate_addresses.append(addr_dict)
        
    return proximate_addresses
