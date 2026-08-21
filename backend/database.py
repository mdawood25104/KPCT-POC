import datetime
from pathlib import Path

from sqlalchemy import Column, DateTime, Float, Integer, String, Text, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

DB_PATH = Path(__file__).resolve().parent / "stcms_poc.db"
DATABASE_URL = f"sqlite:///{DB_PATH.as_posix()}"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class Incident(Base):
    __tablename__ = "incidents"

    id = Column(Integer, primary_key=True, index=True)
    tourist_id = Column(String(50), nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    status = Column(String(20), default="ACTIVE")
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)


class TouristLocation(Base):
    __tablename__ = "tourist_locations"

    id = Column(Integer, primary_key=True, index=True)
    tourist_id = Column(String(50), index=True, nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)


class PointOfInterest(Base):
    __tablename__ = "points_of_interest"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    category = Column(String(50), nullable=False)
    district = Column(String(80), nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    description = Column(Text, nullable=False)
    verified = Column(String(20), default="VERIFIED")


class MarketplaceItem(Base):
    __tablename__ = "marketplace_items"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    category = Column(String(50), nullable=False)
    district = Column(String(80), nullable=False)
    price_from = Column(Integer, nullable=False)
    rating = Column(Float, default=4.5)
    contact = Column(String(120), nullable=False)


class ForeignRegistration(Base):
    __tablename__ = "foreign_registrations"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(120), nullable=False)
    passport_no = Column(String(50), nullable=False, unique=True)
    nationality = Column(String(80), nullable=False)
    hotel_name = Column(String(120), nullable=False)
    district = Column(String(80), nullable=False)
    barcode = Column(String(80), nullable=False, unique=True)
    status = Column(String(20), default="PENDING")
    created_at = Column(DateTime, default=datetime.datetime.utcnow)


class SafetyAlert(Base):
    __tablename__ = "safety_alerts"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(140), nullable=False)
    district = Column(String(80), nullable=False)
    severity = Column(String(20), default="MEDIUM")
    message = Column(Text, nullable=False)
    source = Column(String(80), default="STCMS")
    created_at = Column(DateTime, default=datetime.datetime.utcnow)


def create_tables():
    Base.metadata.create_all(bind=engine)


def seed_demo_data():
    session = SessionLocal()
    try:
        if session.query(PointOfInterest).count() == 0:
            session.add_all([
                PointOfInterest(
                    name="Takht-i-Bahi Monastery",
                    category="Heritage",
                    district="Mardan",
                    latitude=34.3206,
                    longitude=71.9448,
                    description="UNESCO-listed Buddhist monastic complex with visitor guidance.",
                ),
                PointOfInterest(
                    name="Saif-ul-Malook Lake",
                    category="Nature",
                    district="Mansehra",
                    latitude=34.8769,
                    longitude=73.6942,
                    description="High-altitude lake with seasonal access and safety advisories.",
                ),
                PointOfInterest(
                    name="Malam Jabba",
                    category="Adventure",
                    district="Swat",
                    latitude=34.7997,
                    longitude=72.5728,
                    description="Ski resort and adventure activity hub connected to STCMS alerts.",
                ),
            ])

        if session.query(MarketplaceItem).count() == 0:
            session.add_all([
                MarketplaceItem(
                    name="Serena Swat Hotel",
                    category="Hotel",
                    district="Swat",
                    price_from=24000,
                    rating=4.7,
                    contact="reservations@serena-swat.example",
                ),
                MarketplaceItem(
                    name="Hunza-KP Adventure Guides",
                    category="Tour Operator",
                    district="Mansehra",
                    price_from=15000,
                    rating=4.6,
                    contact="guides@example.com",
                ),
                MarketplaceItem(
                    name="KP Handicraft Collective",
                    category="Handicraft",
                    district="Peshawar",
                    price_from=2500,
                    rating=4.8,
                    contact="market@example.com",
                ),
            ])

        if session.query(SafetyAlert).count() == 0:
            session.add_all([
                SafetyAlert(
                    title="Rain advisory for upper districts",
                    district="Swat",
                    severity="MEDIUM",
                    message="Tourists should avoid river banks and check road status before travel.",
                    source="Meteorological Department",
                ),
                SafetyAlert(
                    title="Festival crowd management active",
                    district="Peshawar",
                    severity="LOW",
                    message="Additional Tourism Police teams deployed around cultural event venues.",
                    source="Tourism Police",
                ),
            ])

        session.commit()
    finally:
        session.close()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


create_tables()
seed_demo_data()
