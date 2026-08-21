from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class ORMModel(BaseModel):
    class Config:
        from_attributes = True


class SOSRequest(BaseModel):
    tourist_id: str
    latitude: float
    longitude: float
    description: Optional[str] = "Emergency SOS Triggered"


class SOSResponse(ORMModel):
    id: int
    tourist_id: str
    latitude: float
    longitude: float
    status: str
    description: Optional[str] = None
    created_at: datetime


class IncidentStatusUpdate(BaseModel):
    status: str = Field(pattern="^(ACTIVE|ACKNOWLEDGED|RESOLVED)$")


class ChatQuery(BaseModel):
    tourist_id: str
    message: str
    language: str = "en"


class ChatResponse(BaseModel):
    response: str
    language: str
    intent: str


class TrackingUpdate(BaseModel):
    tourist_id: str
    latitude: float
    longitude: float


class LocationResponse(ORMModel):
    id: int
    tourist_id: str
    latitude: float
    longitude: float
    timestamp: datetime


class POIResponse(ORMModel):
    id: int
    name: str
    category: str
    district: str
    latitude: float
    longitude: float
    description: str
    verified: str


class MarketplaceResponse(ORMModel):
    id: int
    name: str
    category: str
    district: str
    price_from: int
    rating: float
    contact: str


class ForeignRegistrationCreate(BaseModel):
    full_name: str
    passport_no: str
    nationality: str
    hotel_name: str
    district: str


class ForeignRegistrationResponse(ORMModel):
    id: int
    full_name: str
    passport_no: str
    nationality: str
    hotel_name: str
    district: str
    barcode: str
    status: str
    created_at: datetime


class SafetyAlertCreate(BaseModel):
    title: str
    district: str
    severity: str = Field(default="MEDIUM", pattern="^(LOW|MEDIUM|HIGH|CRITICAL)$")
    message: str
    source: str = "STCMS"


class SafetyAlertResponse(ORMModel):
    id: int
    title: str
    district: str
    severity: str
    message: str
    source: str
    created_at: datetime


class AnalyticsResponse(BaseModel):
    active_incidents: int
    resolved_incidents: int
    registered_foreign_tourists: int
    tracked_tourists: int
    poi_count: int
    marketplace_items: int
    alert_count: int
