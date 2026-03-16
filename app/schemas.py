from pydantic import BaseModel, Field, ConfigDict
from typing import Optional

class AddressBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100, description="The name of the location or person.")
    street: str = Field(..., min_length=1, max_length=150, description="The street address.")
    city: str = Field(..., min_length=1, max_length=100, description="The city.")
    state: str = Field(..., min_length=1, max_length=100, description="The state or province.")
    country: str = Field(..., min_length=1, max_length=100, description="The country.")
    latitude: float = Field(..., ge=-90.0, le=90.0, description="The latitude coordinate (between -90 and 90).")
    longitude: float = Field(..., ge=-180.0, le=180.0, description="The longitude coordinate (between -180 and 180).")

class AddressCreate(AddressBase):
    pass

class AddressUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    street: Optional[str] = Field(None, min_length=1, max_length=150)
    city: Optional[str] = Field(None, min_length=1, max_length=100)
    state: Optional[str] = Field(None, min_length=1, max_length=100)
    country: Optional[str] = Field(None, min_length=1, max_length=100)
    latitude: Optional[float] = Field(None, ge=-90.0, le=90.0)
    longitude: Optional[float] = Field(None, ge=-180.0, le=180.0)

class AddressResponse(AddressBase):
    id: int
    model_config = ConfigDict(from_attributes=True)

# Used for the proximity query response which includes the calculated distance
class AddressDistanceResponse(AddressResponse):
    distance_km: float
