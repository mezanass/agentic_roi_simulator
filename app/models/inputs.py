from typing import Optional
from pydantic import BaseModel, Field

class UniversalInputs(BaseModel):
    U1: int = Field(..., ge=3)
    U2: Optional[float] = Field(None, ge=5, le=15)
    U3: int = Field(..., ge=1)
    U4: float = Field(..., ge=5000, le=100000)
    U5: float = Field(0.15, ge=0.05, le=0.25)
    U6: float = Field(5000, ge=0, le=20000)
    U7: float = Field(0, ge=0)
    U8: float = Field(0, ge=0)
    U9: float = Field(0, ge=0)
    U10: float = Field(0, ge=0)
    U11: float = Field(0, ge=0)
    U12: float = Field(0, ge=0)
    U13: float = Field(0, ge=0)
    U14: float = Field(..., ge=50000)
    U15: int = Field(..., ge=1)
    U16: float = Field(..., ge=10000)
    U17: float = Field(0, ge=0)
    U18: float = Field(..., ge=5000)
    U19: float = Field(0, ge=0, le=0.5)
    U20: float = Field(0, ge=0)
    U21: Optional[int] = Field(None, ge=100)

class DomainD1Inputs(BaseModel):
    D1_1: float = Field(..., ge=1, le=480, alias="D1.1")
    D1_2: float = Field(..., ge=0.5, alias="D1.2")
    class Config:
        populate_by_name = True

class DomainInputs(BaseModel):
    D1: Optional[DomainD1Inputs] = None