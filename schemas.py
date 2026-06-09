from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class BookingInquiries(BaseModel):
    professional_id: int
    requester_name: Optional[str]=None
    requester_phone: Optional[str]=None
    preferred_start_date_dt: Optional[Any]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadBookingInquiries(BaseModel):
    professional_id: int
    requester_name: Optional[str]=None
    requester_phone: Optional[str]=None
    preferred_start_date_dt: Optional[Any]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Cuisines(BaseModel):
    name: str


class ReadCuisines(BaseModel):
    name: str
    class Config:
        from_attributes = True


class Locations(BaseModel):
    name: str
    zone: Optional[str]=None


class ReadLocations(BaseModel):
    name: str
    zone: Optional[str]=None
    class Config:
        from_attributes = True


class ProfessionalCuisines(BaseModel):
    professional_id: int
    cuisine_id: int


class ReadProfessionalCuisines(BaseModel):
    professional_id: int
    cuisine_id: int
    class Config:
        from_attributes = True


class ProfessionalLocations(BaseModel):
    professional_id: int
    location_id: int


class ReadProfessionalLocations(BaseModel):
    professional_id: int
    location_id: int
    class Config:
        from_attributes = True


class ProfessionalProfiles(BaseModel):
    professional_id: int
    photo_url: Optional[str]=None
    is_verified: Optional[Union[int, float]]=None
    salary_min: Optional[Union[int, float]]=None
    salary_max: Optional[Union[int, float]]=None
    experience_years: Optional[Union[int, float]]=None
    bio: Optional[str]=None
    availability_status: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadProfessionalProfiles(BaseModel):
    professional_id: int
    photo_url: Optional[str]=None
    is_verified: Optional[Union[int, float]]=None
    salary_min: Optional[Union[int, float]]=None
    salary_max: Optional[Union[int, float]]=None
    experience_years: Optional[Union[int, float]]=None
    bio: Optional[str]=None
    availability_status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Professionals(BaseModel):
    name: str
    category: str
    rating: Optional[float]=None
    salary: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadProfessionals(BaseModel):
    name: str
    category: str
    rating: Optional[float]=None
    salary: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Reviews(BaseModel):
    professional_id: int
    reviewer_name: Optional[str]=None
    rating: Optional[Union[int, float]]=None
    comment: Optional[str]=None
    review_date_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadReviews(BaseModel):
    professional_id: int
    reviewer_name: Optional[str]=None
    rating: Optional[Union[int, float]]=None
    comment: Optional[str]=None
    review_date_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    is_verified: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    is_verified: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostProfessionalProfiles(BaseModel):
    professional_id: int = Field(...)
    photo_url: Optional[str]=None
    is_verified: Optional[int]=None
    salary_min: Optional[int]=None
    salary_max: Optional[int]=None
    experience_years: Optional[int]=None
    bio: Optional[str]=None
    availability_status: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProfessionals(BaseModel):
    name: str = Field(..., max_length=100)
    category: str = Field(..., max_length=30)
    rating: Optional[Any]=None
    salary: Optional[int]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostReviews(BaseModel):
    professional_id: Union[int, float] = Field(...)
    reviewer_name: Optional[str]=None
    rating: Optional[Union[int, float]]=None
    comment: Optional[str]=None
    review_date_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutReviewsId(BaseModel):
    id: str = Field(..., max_length=100)
    professional_id: Union[int, float] = Field(...)
    reviewer_name: Optional[str]=None
    rating: Optional[Union[int, float]]=None
    comment: Optional[str]=None
    review_date_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    is_verified: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    is_verified: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProfessionalCuisines(BaseModel):
    professional_id: Union[int, float] = Field(...)
    cuisine_id: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PutProfessionalCuisinesId(BaseModel):
    id: str = Field(..., max_length=100)
    professional_id: Union[int, float] = Field(...)
    cuisine_id: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PostProfessionalLocations(BaseModel):
    professional_id: Union[int, float] = Field(...)
    location_id: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PutProfessionalLocationsId(BaseModel):
    id: str = Field(..., max_length=100)
    professional_id: Union[int, float] = Field(...)
    location_id: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PostLocations(BaseModel):
    name: str = Field(..., max_length=100)
    zone: Optional[str]=None

    class Config:
        from_attributes = True



class PutLocationsId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    zone: Optional[str]=None

    class Config:
        from_attributes = True



class PostBookingInquiries(BaseModel):
    professional_id: Union[int, float] = Field(...)
    requester_name: Optional[str]=None
    requester_phone: Optional[str]=None
    preferred_start_date_dt: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutBookingInquiriesId(BaseModel):
    id: str = Field(..., max_length=100)
    professional_id: Union[int, float] = Field(...)
    requester_name: Optional[str]=None
    requester_phone: Optional[str]=None
    preferred_start_date_dt: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCuisines(BaseModel):
    name: str = Field(..., max_length=50)

    class Config:
        from_attributes = True



class PutCuisinesId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=50)

    class Config:
        from_attributes = True



class PutProfessionalsId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    category: str = Field(..., max_length=30)
    rating: Optional[Any]=None
    salary: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProfessionalProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    professional_id: Union[int, float] = Field(...)
    photo_url: Optional[str]=None
    is_verified: Optional[Union[int, float]]=None
    salary_min: Optional[Union[int, float]]=None
    salary_max: Optional[Union[int, float]]=None
    experience_years: Optional[Union[int, float]]=None
    bio: Optional[str]=None
    availability_status: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetProfessionalCuisinesIdQueryParams(BaseModel):
    """Query parameter validation for get_professional_cuisines_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProfessionalProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_professional_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProfessionalsIdQueryParams(BaseModel):
    """Query parameter validation for get_professionals_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetReviewsIdQueryParams(BaseModel):
    """Query parameter validation for get_reviews_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteReviewsIdQueryParams(BaseModel):
    """Query parameter validation for delete_reviews_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProfessionalCuisinesIdQueryParams(BaseModel):
    """Query parameter validation for delete_professional_cuisines_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProfessionalLocationsIdQueryParams(BaseModel):
    """Query parameter validation for get_professional_locations_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProfessionalLocationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_professional_locations_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetLocationsIdQueryParams(BaseModel):
    """Query parameter validation for get_locations_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetBookingInquiriesIdQueryParams(BaseModel):
    """Query parameter validation for get_booking_inquiries_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBookingInquiriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_booking_inquiries_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCuisinesIdQueryParams(BaseModel):
    """Query parameter validation for get_cuisines_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCuisinesIdQueryParams(BaseModel):
    """Query parameter validation for delete_cuisines_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteLocationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_locations_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProfessionalsIdQueryParams(BaseModel):
    """Query parameter validation for delete_professionals_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProfessionalProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_professional_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
