from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List

from app import models, schemas, crud
from app.database import engine, get_db
from app.logger import logger

# Create the database tables if they do not exist
models.Base.metadata.create_all(bind=engine)

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting up Address Book API")
    yield

app = FastAPI(
    title="Address Book API",
    description="A minimal API to manage an address book and perform spatial queries.",
    version="1.0.0",
    lifespan=lifespan,
)

@app.post("/addresses/", response_model=schemas.AddressResponse, status_code=201)
def create_address(address: schemas.AddressCreate, db: Session = Depends(get_db)):
    logger.info(f"Endpoint hit: Create address - {address.name}")
    return crud.create_address(db=db, address=address)

@app.get("/addresses/", response_model=List[schemas.AddressResponse])
def read_addresses(skip: int = Query(0, ge=0), limit: int = Query(100, ge=1, le=100), db: Session = Depends(get_db)):
    logger.info(f"Endpoint hit: Read addresses (skip={skip}, limit={limit})")
    addresses = crud.get_addresses(db, skip=skip, limit=limit)
    return addresses

@app.get("/addresses/{address_id}", response_model=schemas.AddressResponse)
def read_address(address_id: int, db: Session = Depends(get_db)):
    logger.info(f"Endpoint hit: Read address ID {address_id}")
    db_address = crud.get_address(db, address_id=address_id)
    if db_address is None:
        logger.warning(f"Address ID {address_id} not found")
        raise HTTPException(status_code=404, detail="Address not found")
    return db_address

@app.put("/addresses/{address_id}", response_model=schemas.AddressResponse)
def update_address(address_id: int, address_update: schemas.AddressUpdate, db: Session = Depends(get_db)):
    logger.info(f"Endpoint hit: Update address ID {address_id}")
    db_address = crud.get_address(db, address_id=address_id)
    if db_address is None:
        logger.warning(f"Address ID {address_id} not found during update")
        raise HTTPException(status_code=404, detail="Address not found")
    
    return crud.update_address(db=db, address_id=address_id, address_update=address_update)

@app.delete("/addresses/{address_id}", status_code=204)
def delete_address(address_id: int, db: Session = Depends(get_db)):
    logger.info(f"Endpoint hit: Delete address ID {address_id}")
    db_address = crud.get_address(db, address_id=address_id)
    if db_address is None:
        logger.warning(f"Address ID {address_id} not found during delete")
        raise HTTPException(status_code=404, detail="Address not found")
    crud.delete_address(db=db, address_id=address_id)
    return None

@app.get("/addresses/search/proximity", response_model=List[schemas.AddressDistanceResponse])
def get_addresses_in_proximity(
    latitude: float = Query(..., ge=-90.0, le=90.0, description="Target latitude"),
    longitude: float = Query(..., ge=-180.0, le=180.0, description="Target longitude"),
    distance_km: float = Query(..., gt=0.0, description="Maximum distance in kilometers"),
    db: Session = Depends(get_db)
):
    """
    Find coordinates within a given distance from given coordinates
    """
    logger.info(f"Endpoint hit: Proximity search lat={latitude}, lon={longitude}, max_dist={distance_km}km")
    addresses = crud.get_addresses_within_distance(
        db=db, 
        lat=latitude, 
        lon=longitude, 
        max_distance_km=distance_km
    )
    return addresses
