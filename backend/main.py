import uuid

from fastapi import Depends, FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import func
from sqlalchemy.orm import Session

try:
    from . import database as db
    from . import schemas
    from .websocket_mgr import manager
except ImportError:
    import database as db
    import schemas
    from websocket_mgr import manager

app = FastAPI(
    title="KP Smart Tourism Command & Monitoring System POC",
    description="Runnable POC for STCMS tourist safety, registration, POI, marketplace, alerts, and analytics workflows.",
    version="0.2.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/v1/health")
def health_check():
    return {"status": "ok", "service": "stcms-poc"}


@app.post("/api/v1/sos", response_model=schemas.SOSResponse)
async def trigger_sos(payload: schemas.SOSRequest, session: Session = Depends(db.get_db)):
    incident = db.Incident(
        tourist_id=payload.tourist_id,
        latitude=payload.latitude,
        longitude=payload.longitude,
        description=payload.description,
        status="ACTIVE",
    )
    session.add(incident)
    session.commit()
    session.refresh(incident)

    await manager.broadcast_to_role(
        {
            "event": "NEW_SOS_ALERT",
            "incident_id": incident.id,
            "tourist_id": incident.tourist_id,
            "latitude": incident.latitude,
            "longitude": incident.longitude,
            "status": incident.status,
            "timestamp": incident.created_at.isoformat(),
        },
        role="police",
    )
    return incident


@app.get("/api/v1/incidents", response_model=list[schemas.SOSResponse])
def list_incidents(session: Session = Depends(db.get_db)):
    return session.query(db.Incident).order_by(db.Incident.created_at.desc()).limit(50).all()


@app.patch("/api/v1/incidents/{incident_id}", response_model=schemas.SOSResponse)
async def update_incident_status(
    incident_id: int,
    payload: schemas.IncidentStatusUpdate,
    session: Session = Depends(db.get_db),
):
    incident = session.get(db.Incident, incident_id)
    if incident is None:
        raise HTTPException(status_code=404, detail="Incident not found")

    incident.status = payload.status
    session.commit()
    session.refresh(incident)

    await manager.broadcast_to_role(
        {
            "event": "INCIDENT_STATUS_UPDATED",
            "incident_id": incident.id,
            "tourist_id": incident.tourist_id,
            "status": incident.status,
        },
        role="police",
    )
    return incident


@app.post("/api/v1/tracking", response_model=schemas.LocationResponse)
async def create_tracking_update(
    payload: schemas.TrackingUpdate,
    session: Session = Depends(db.get_db),
):
    location = db.TouristLocation(
        tourist_id=payload.tourist_id,
        latitude=payload.latitude,
        longitude=payload.longitude,
    )
    session.add(location)
    session.commit()
    session.refresh(location)

    await manager.broadcast_to_role(
        {
            "event": "LOCATION_UPDATE",
            "tourist_id": payload.tourist_id,
            "latitude": payload.latitude,
            "longitude": payload.longitude,
        },
        role="police",
    )
    return location


@app.get("/api/v1/pois", response_model=list[schemas.POIResponse])
def list_pois(district: str | None = None, session: Session = Depends(db.get_db)):
    query = session.query(db.PointOfInterest)
    if district:
        query = query.filter(db.PointOfInterest.district.ilike(f"%{district}%"))
    return query.order_by(db.PointOfInterest.name).all()


@app.get("/api/v1/marketplace", response_model=list[schemas.MarketplaceResponse])
def list_marketplace(category: str | None = None, session: Session = Depends(db.get_db)):
    query = session.query(db.MarketplaceItem)
    if category:
        query = query.filter(db.MarketplaceItem.category.ilike(f"%{category}%"))
    return query.order_by(db.MarketplaceItem.rating.desc()).all()


@app.post("/api/v1/registrations", response_model=schemas.ForeignRegistrationResponse)
def create_foreign_registration(
    payload: schemas.ForeignRegistrationCreate,
    session: Session = Depends(db.get_db),
):
    existing = (
        session.query(db.ForeignRegistration)
        .filter(db.ForeignRegistration.passport_no == payload.passport_no)
        .first()
    )
    if existing:
        return existing

    registration = db.ForeignRegistration(
        full_name=payload.full_name,
        passport_no=payload.passport_no,
        nationality=payload.nationality,
        hotel_name=payload.hotel_name,
        district=payload.district,
        barcode=f"STCMS-{uuid.uuid4().hex[:10].upper()}",
        status="VERIFIED",
    )
    session.add(registration)
    session.commit()
    session.refresh(registration)
    return registration


@app.get("/api/v1/registrations", response_model=list[schemas.ForeignRegistrationResponse])
def list_foreign_registrations(session: Session = Depends(db.get_db)):
    return (
        session.query(db.ForeignRegistration)
        .order_by(db.ForeignRegistration.created_at.desc())
        .limit(25)
        .all()
    )


@app.post("/api/v1/alerts", response_model=schemas.SafetyAlertResponse)
async def create_safety_alert(
    payload: schemas.SafetyAlertCreate,
    session: Session = Depends(db.get_db),
):
    alert = db.SafetyAlert(**payload.model_dump())
    session.add(alert)
    session.commit()
    session.refresh(alert)

    await manager.broadcast_to_role(
        {
            "event": "SAFETY_ALERT",
            "alert_id": alert.id,
            "title": alert.title,
            "district": alert.district,
            "severity": alert.severity,
            "message": alert.message,
        },
        role="police",
    )
    return alert


@app.get("/api/v1/alerts", response_model=list[schemas.SafetyAlertResponse])
def list_safety_alerts(session: Session = Depends(db.get_db)):
    return session.query(db.SafetyAlert).order_by(db.SafetyAlert.created_at.desc()).limit(25).all()


@app.get("/api/v1/analytics", response_model=schemas.AnalyticsResponse)
def get_analytics(session: Session = Depends(db.get_db)):
    tracked_tourists = session.query(func.count(func.distinct(db.TouristLocation.tourist_id))).scalar()
    return schemas.AnalyticsResponse(
        active_incidents=session.query(db.Incident).filter(db.Incident.status != "RESOLVED").count(),
        resolved_incidents=session.query(db.Incident).filter(db.Incident.status == "RESOLVED").count(),
        registered_foreign_tourists=session.query(db.ForeignRegistration).count(),
        tracked_tourists=tracked_tourists or 0,
        poi_count=session.query(db.PointOfInterest).count(),
        marketplace_items=session.query(db.MarketplaceItem).count(),
        alert_count=session.query(db.SafetyAlert).count(),
    )


@app.post("/api/v1/ai/chat", response_model=schemas.ChatResponse)
async def ai_chat_assistant(query: schemas.ChatQuery):
    msg = query.message.lower()
    if any(word in msg for word in ["hotel", "stay", "room", "booking"]):
        reply = "I found verified stays in Swat, Mansehra, and Peshawar. Use the marketplace panel for listings and contacts."
        intent = "booking"
    elif any(word in msg for word in ["police", "help", "sos", "emergency"]):
        reply = "If this is urgent, trigger SOS now. STCMS will notify Tourism Police and the 1422/911 workflow."
        intent = "emergency"
    elif any(word in msg for word in ["route", "itinerary", "trip", "travel"]):
        reply = "Suggested itinerary: Peshawar heritage walk, Takht-i-Bahi, then Swat. Check safety alerts before departure."
        intent = "itinerary"
    elif any(word in msg for word in ["weather", "rain", "road", "traffic"]):
        reply = "Current demo advisory: upper districts may have rain. Avoid river banks and verify road status before travel."
        intent = "advisory"
    else:
        reply = "I can help with SOS, hotel discovery, route planning, heritage places, registration, and safety advisories."
        intent = "general"
    return schemas.ChatResponse(response=reply, language=query.language, intent=intent)


@app.websocket("/ws/police")
async def police_websocket(websocket: WebSocket):
    await manager.connect(websocket, role="police")
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket, role="police")


@app.websocket("/ws/track/{tourist_id}")
async def tourist_tracking_websocket(
    websocket: WebSocket,
    tourist_id: str,
    session: Session = Depends(db.get_db),
):
    await manager.connect(websocket, role="tourist")
    try:
        while True:
            data = await websocket.receive_json()
            lat, lng = data.get("latitude"), data.get("longitude")
            if lat is not None and lng is not None:
                loc_record = db.TouristLocation(
                    tourist_id=tourist_id,
                    latitude=lat,
                    longitude=lng,
                )
                session.add(loc_record)
                session.commit()

                await manager.broadcast_to_role(
                    {
                        "event": "LOCATION_UPDATE",
                        "tourist_id": tourist_id,
                        "latitude": lat,
                        "longitude": lng,
                    },
                    role="police",
                )
    except WebSocketDisconnect:
        manager.disconnect(websocket, role="tourist")
