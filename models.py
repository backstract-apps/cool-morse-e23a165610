from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class BookingInquiries(Base):
    __tablename__ = "booking_inquiries"

    id = Column(Integer, primary_key=True, autoincrement=True)
    professional_id = Column(Integer)
    requester_name = Column(String, nullable=True)
    requester_phone = Column(String, nullable=True)
    preferred_start_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    status = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Cuisines(Base):
    __tablename__ = "cuisines"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)


class Locations(Base):
    __tablename__ = "locations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    zone = Column(String, nullable=True)


class ProfessionalCuisines(Base):
    __tablename__ = "professional_cuisines"

    id = Column(Integer, primary_key=True, autoincrement=True)
    professional_id = Column(Integer)
    cuisine_id = Column(Integer)


class ProfessionalLocations(Base):
    __tablename__ = "professional_locations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    professional_id = Column(Integer)
    location_id = Column(Integer)


class ProfessionalProfiles(Base):
    __tablename__ = "professional_profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    professional_id = Column(Integer)
    photo_url = Column(String, nullable=True)
    is_verified = Column(Integer, nullable=True)
    salary_min = Column(Integer, nullable=True)
    salary_max = Column(Integer, nullable=True)
    experience_years = Column(Integer, nullable=True)
    bio = Column(String, nullable=True)
    availability_status = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Professionals(Base):
    __tablename__ = "professionals"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    category = Column(String)
    rating = Column(Float, nullable=True)
    salary = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Reviews(Base):
    __tablename__ = "reviews"

    id = Column(Integer, primary_key=True, autoincrement=True)
    professional_id = Column(Integer)
    reviewer_name = Column(String, nullable=True)
    rating = Column(Integer, nullable=True)
    comment = Column(String, nullable=True)
    review_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    is_verified = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


