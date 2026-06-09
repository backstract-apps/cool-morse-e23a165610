from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_professional_locations(
    request: Request,
    db: Session,
):

    query = db.query(models.ProfessionalLocations)

    professional_locations_all = query.all()
    professional_locations_all = (
        [new_data.to_dict() for new_data in professional_locations_all]
        if professional_locations_all
        else professional_locations_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"professional_locations_all": professional_locations_all},
    }
    return res


async def get_professional_cuisines(
    request: Request,
    db: Session,
):

    query = db.query(models.ProfessionalCuisines)

    professional_cuisines_all = query.all()
    professional_cuisines_all = (
        [new_data.to_dict() for new_data in professional_cuisines_all]
        if professional_cuisines_all
        else professional_cuisines_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"professional_cuisines_all": professional_cuisines_all},
    }
    return res


async def get_professional_cuisines_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProfessionalCuisines)
    query = query.filter(and_(models.ProfessionalCuisines.id == id))

    professional_cuisines_one = query.first()

    professional_cuisines_one = (
        (
            professional_cuisines_one.to_dict()
            if hasattr(professional_cuisines_one, "to_dict")
            else vars(professional_cuisines_one)
        )
        if professional_cuisines_one
        else professional_cuisines_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"professional_cuisines_one": professional_cuisines_one},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """OIr-FJx2T_yfS-R5ziVcUdNf4HaG0h7qAEOTgH62sO8="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJyYWh1bGthdGhheWF0MDAwQGdtYWlsLmNvbSIsICJ1c2VyX2lkIjogImU5OGJmZmVhMDlhZDQxOTliYTA3NzcyYjIxMWE3MDAzIiwgIm9yZ19pZCI6ICJOQSIsICJzdGF0ZSI6ICJzaWdudXAiLCAicm9sZV9uYW1lIjogIk5BIiwgInJvbGVfaWQiOiAiTkEiLCAicGxhbl9pZCI6ICIxMDEiLCAiYWNjb3VudF92ZXJpZmllZCI6ICIxIiwgImFjY291bnRfc3RhdHVzIjogIjAiLCAidXNlcl9uYW1lIjogIlJhaHVsS2F0aGF5YXQiLCAic2lnbnVwX3F1ZXN0aW9uIjogMywgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3ODE1ODcwODksICJleHBpcnlfdGltZSI6IDE3ODE1ODcwODl93f2xevnFmciNGW5va0F7CZW9pKhZ5oQvFv5j12rJtw6D__hy5d5Gxg8uScjsz6H8ePp8UlU2HIa1hOs8HiW7Bw",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://api-release.beemerbenzbentley.site/sigma/api/v1/sso/auth/google/login?collection_id=coll_4a79de6809e74ca4bfaca16f14881407",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_professional_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.ProfessionalProfiles)

    professional_profiles_all = query.all()
    professional_profiles_all = (
        [new_data.to_dict() for new_data in professional_profiles_all]
        if professional_profiles_all
        else professional_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"professional_profiles_all": professional_profiles_all},
    }
    return res


async def get_professional_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProfessionalProfiles)
    query = query.filter(and_(models.ProfessionalProfiles.id == id))

    professional_profiles_one = query.first()

    professional_profiles_one = (
        (
            professional_profiles_one.to_dict()
            if hasattr(professional_profiles_one, "to_dict")
            else vars(professional_profiles_one)
        )
        if professional_profiles_one
        else professional_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"professional_profiles_one": professional_profiles_one},
    }
    return res


async def post_professional_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfessionalProfiles,
):
    professional_id: Union[int, float] = raw_data.professional_id
    photo_url: str = raw_data.photo_url
    is_verified: Union[int, float] = raw_data.is_verified
    salary_min: Union[int, float] = raw_data.salary_min
    salary_max: Union[int, float] = raw_data.salary_max
    experience_years: Union[int, float] = raw_data.experience_years
    bio: str = raw_data.bio
    availability_status: str = raw_data.availability_status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "bio": bio,
        "photo_url": photo_url,
        "salary_max": salary_max,
        "salary_min": salary_min,
        "is_verified": is_verified,
        "created_at_dt": created_at_dt,
        "professional_id": professional_id,
        "experience_years": experience_years,
        "availability_status": availability_status,
    }
    new_professional_profiles = models.ProfessionalProfiles(**record_to_be_added)
    db.add(new_professional_profiles)
    db.commit()
    db.refresh(new_professional_profiles)
    professional_profiles_inserted_record = new_professional_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "professional_profiles_inserted_record": professional_profiles_inserted_record
        },
    }
    return res


async def get_professionals(
    request: Request,
    db: Session,
):

    query = db.query(models.Professionals)

    professionals_all = query.all()
    professionals_all = (
        [new_data.to_dict() for new_data in professionals_all]
        if professionals_all
        else professionals_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"professionals_all": professionals_all},
    }
    return res


async def get_professionals_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Professionals)
    query = query.filter(and_(models.Professionals.id == id))

    professionals_one = query.first()

    professionals_one = (
        (
            professionals_one.to_dict()
            if hasattr(professionals_one, "to_dict")
            else vars(professionals_one)
        )
        if professionals_one
        else professionals_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"professionals_one": professionals_one},
    }
    return res


async def post_professionals(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfessionals,
):
    name: str = raw_data.name
    category: str = raw_data.category
    rating: float = raw_data.rating
    salary: Union[int, float] = raw_data.salary
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "rating": rating,
        "salary": salary,
        "category": category,
        "created_at_dt": created_at_dt,
    }
    new_professionals = models.Professionals(**record_to_be_added)
    db.add(new_professionals)
    db.commit()
    db.refresh(new_professionals)
    professionals_inserted_record = new_professionals.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"professionals_inserted_record": professionals_inserted_record},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def get_reviews(
    request: Request,
    db: Session,
):

    query = db.query(models.Reviews)

    reviews_all = query.all()
    reviews_all = (
        [new_data.to_dict() for new_data in reviews_all] if reviews_all else reviews_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_all": reviews_all},
    }
    return res


async def get_reviews_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Reviews)
    query = query.filter(and_(models.Reviews.id == id))

    reviews_one = query.first()

    reviews_one = (
        (
            reviews_one.to_dict()
            if hasattr(reviews_one, "to_dict")
            else vars(reviews_one)
        )
        if reviews_one
        else reviews_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_one": reviews_one},
    }
    return res


async def post_reviews(
    request: Request,
    db: Session,
    raw_data: schemas.PostReviews,
):
    professional_id: Union[int, float] = raw_data.professional_id
    reviewer_name: str = raw_data.reviewer_name
    rating: Union[int, float] = raw_data.rating
    comment: str = raw_data.comment
    review_date_dt: str = convert_to_datetime(raw_data.review_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "rating": rating,
        "comment": comment,
        "created_at_dt": created_at_dt,
        "reviewer_name": reviewer_name,
        "review_date_dt": review_date_dt,
        "professional_id": professional_id,
    }
    new_reviews = models.Reviews(**record_to_be_added)
    db.add(new_reviews)
    db.commit()
    db.refresh(new_reviews)
    reviews_inserted_record = new_reviews.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_inserted_record": reviews_inserted_record},
    }
    return res


async def put_reviews_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutReviewsId,
):
    id: str = raw_data.id
    professional_id: Union[int, float] = raw_data.professional_id
    reviewer_name: str = raw_data.reviewer_name
    rating: Union[int, float] = raw_data.rating
    comment: str = raw_data.comment
    review_date_dt: str = convert_to_datetime(raw_data.review_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Reviews)
    query = query.filter(and_(models.Reviews.id == id))
    reviews_edited_record = query.first()

    if reviews_edited_record:
        for key, value in {
            "id": id,
            "rating": rating,
            "comment": comment,
            "created_at_dt": created_at_dt,
            "reviewer_name": reviewer_name,
            "review_date_dt": review_date_dt,
            "professional_id": professional_id,
        }.items():
            setattr(reviews_edited_record, key, value)

        db.commit()

        db.refresh(reviews_edited_record)

        reviews_edited_record = (
            reviews_edited_record.to_dict()
            if hasattr(reviews_edited_record, "to_dict")
            else vars(reviews_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_edited_record": reviews_edited_record},
    }
    return res


async def delete_reviews_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Reviews)
    query = query.filter(and_(models.Reviews.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        reviews_deleted = record_to_delete.to_dict()
    else:
        reviews_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_deleted": reviews_deleted},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    is_verified: Union[int, float] = raw_data.is_verified
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "is_verified": is_verified,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    is_verified: Union[int, float] = raw_data.is_verified
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "is_verified": is_verified,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """OIr-FJx2T_yfS-R5ziVcUdNf4HaG0h7qAEOTgH62sO8="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_professional_cuisines(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfessionalCuisines,
):
    professional_id: Union[int, float] = raw_data.professional_id
    cuisine_id: Union[int, float] = raw_data.cuisine_id

    record_to_be_added = {"cuisine_id": cuisine_id, "professional_id": professional_id}
    new_professional_cuisines = models.ProfessionalCuisines(**record_to_be_added)
    db.add(new_professional_cuisines)
    db.commit()
    db.refresh(new_professional_cuisines)
    professional_cuisines_inserted_record = new_professional_cuisines.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "professional_cuisines_inserted_record": professional_cuisines_inserted_record
        },
    }
    return res


async def put_professional_cuisines_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProfessionalCuisinesId,
):
    id: str = raw_data.id
    professional_id: Union[int, float] = raw_data.professional_id
    cuisine_id: Union[int, float] = raw_data.cuisine_id

    query = db.query(models.ProfessionalCuisines)
    query = query.filter(and_(models.ProfessionalCuisines.id == id))
    professional_cuisines_edited_record = query.first()

    if professional_cuisines_edited_record:
        for key, value in {
            "id": id,
            "cuisine_id": cuisine_id,
            "professional_id": professional_id,
        }.items():
            setattr(professional_cuisines_edited_record, key, value)

        db.commit()

        db.refresh(professional_cuisines_edited_record)

        professional_cuisines_edited_record = (
            professional_cuisines_edited_record.to_dict()
            if hasattr(professional_cuisines_edited_record, "to_dict")
            else vars(professional_cuisines_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "professional_cuisines_edited_record": professional_cuisines_edited_record
        },
    }
    return res


async def delete_professional_cuisines_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProfessionalCuisines)
    query = query.filter(and_(models.ProfessionalCuisines.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        professional_cuisines_deleted = record_to_delete.to_dict()
    else:
        professional_cuisines_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"professional_cuisines_deleted": professional_cuisines_deleted},
    }
    return res


async def get_professional_locations_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProfessionalLocations)
    query = query.filter(and_(models.ProfessionalLocations.id == id))

    professional_locations_one = query.first()

    professional_locations_one = (
        (
            professional_locations_one.to_dict()
            if hasattr(professional_locations_one, "to_dict")
            else vars(professional_locations_one)
        )
        if professional_locations_one
        else professional_locations_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"professional_locations_one": professional_locations_one},
    }
    return res


async def post_professional_locations(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfessionalLocations,
):
    professional_id: Union[int, float] = raw_data.professional_id
    location_id: Union[int, float] = raw_data.location_id

    record_to_be_added = {
        "location_id": location_id,
        "professional_id": professional_id,
    }
    new_professional_locations = models.ProfessionalLocations(**record_to_be_added)
    db.add(new_professional_locations)
    db.commit()
    db.refresh(new_professional_locations)
    professional_locations_inserted_record = new_professional_locations.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "professional_locations_inserted_record": professional_locations_inserted_record
        },
    }
    return res


async def put_professional_locations_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProfessionalLocationsId,
):
    id: str = raw_data.id
    professional_id: Union[int, float] = raw_data.professional_id
    location_id: Union[int, float] = raw_data.location_id

    query = db.query(models.ProfessionalLocations)
    query = query.filter(and_(models.ProfessionalLocations.id == id))
    professional_locations_edited_record = query.first()

    if professional_locations_edited_record:
        for key, value in {
            "id": id,
            "location_id": location_id,
            "professional_id": professional_id,
        }.items():
            setattr(professional_locations_edited_record, key, value)

        db.commit()

        db.refresh(professional_locations_edited_record)

        professional_locations_edited_record = (
            professional_locations_edited_record.to_dict()
            if hasattr(professional_locations_edited_record, "to_dict")
            else vars(professional_locations_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "professional_locations_edited_record": professional_locations_edited_record
        },
    }
    return res


async def delete_professional_locations_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProfessionalLocations)
    query = query.filter(and_(models.ProfessionalLocations.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        professional_locations_deleted = record_to_delete.to_dict()
    else:
        professional_locations_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"professional_locations_deleted": professional_locations_deleted},
    }
    return res


async def get_locations(
    request: Request,
    db: Session,
):

    query = db.query(models.Locations)

    locations_all = query.all()
    locations_all = (
        [new_data.to_dict() for new_data in locations_all]
        if locations_all
        else locations_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"locations_all": locations_all},
    }
    return res


async def get_booking_inquiries(
    request: Request,
    db: Session,
):

    query = db.query(models.BookingInquiries)

    booking_inquiries_all = query.all()
    booking_inquiries_all = (
        [new_data.to_dict() for new_data in booking_inquiries_all]
        if booking_inquiries_all
        else booking_inquiries_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"booking_inquiries_all": booking_inquiries_all},
    }
    return res


async def get_locations_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Locations)
    query = query.filter(and_(models.Locations.id == id))

    locations_one = query.first()

    locations_one = (
        (
            locations_one.to_dict()
            if hasattr(locations_one, "to_dict")
            else vars(locations_one)
        )
        if locations_one
        else locations_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"locations_one": locations_one},
    }
    return res


async def post_locations(
    request: Request,
    db: Session,
    raw_data: schemas.PostLocations,
):
    name: str = raw_data.name
    zone: str = raw_data.zone

    record_to_be_added = {"name": name, "zone": zone}
    new_locations = models.Locations(**record_to_be_added)
    db.add(new_locations)
    db.commit()
    db.refresh(new_locations)
    locations_inserted_record = new_locations.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"locations_inserted_record": locations_inserted_record},
    }
    return res


async def put_locations_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutLocationsId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    zone: str = raw_data.zone

    query = db.query(models.Locations)
    query = query.filter(and_(models.Locations.id == id))
    locations_edited_record = query.first()

    if locations_edited_record:
        for key, value in {"id": id, "name": name, "zone": zone}.items():
            setattr(locations_edited_record, key, value)

        db.commit()

        db.refresh(locations_edited_record)

        locations_edited_record = (
            locations_edited_record.to_dict()
            if hasattr(locations_edited_record, "to_dict")
            else vars(locations_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"locations_edited_record": locations_edited_record},
    }
    return res


async def get_booking_inquiries_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BookingInquiries)
    query = query.filter(and_(models.BookingInquiries.id == id))

    booking_inquiries_one = query.first()

    booking_inquiries_one = (
        (
            booking_inquiries_one.to_dict()
            if hasattr(booking_inquiries_one, "to_dict")
            else vars(booking_inquiries_one)
        )
        if booking_inquiries_one
        else booking_inquiries_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"booking_inquiries_one": booking_inquiries_one},
    }
    return res


async def post_booking_inquiries(
    request: Request,
    db: Session,
    raw_data: schemas.PostBookingInquiries,
):
    professional_id: Union[int, float] = raw_data.professional_id
    requester_name: str = raw_data.requester_name
    requester_phone: str = raw_data.requester_phone
    preferred_start_date_dt: str = convert_to_datetime(raw_data.preferred_start_date_dt)
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "status": status,
        "created_at_dt": created_at_dt,
        "requester_name": requester_name,
        "professional_id": professional_id,
        "requester_phone": requester_phone,
        "preferred_start_date_dt": preferred_start_date_dt,
    }
    new_booking_inquiries = models.BookingInquiries(**record_to_be_added)
    db.add(new_booking_inquiries)
    db.commit()
    db.refresh(new_booking_inquiries)
    booking_inquiries_inserted_record = new_booking_inquiries.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "booking_inquiries_inserted_record": booking_inquiries_inserted_record
        },
    }
    return res


async def put_booking_inquiries_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBookingInquiriesId,
):
    id: str = raw_data.id
    professional_id: Union[int, float] = raw_data.professional_id
    requester_name: str = raw_data.requester_name
    requester_phone: str = raw_data.requester_phone
    preferred_start_date_dt: str = convert_to_datetime(raw_data.preferred_start_date_dt)
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.BookingInquiries)
    query = query.filter(and_(models.BookingInquiries.id == id))
    booking_inquiries_edited_record = query.first()

    if booking_inquiries_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "created_at_dt": created_at_dt,
            "requester_name": requester_name,
            "professional_id": professional_id,
            "requester_phone": requester_phone,
            "preferred_start_date_dt": preferred_start_date_dt,
        }.items():
            setattr(booking_inquiries_edited_record, key, value)

        db.commit()

        db.refresh(booking_inquiries_edited_record)

        booking_inquiries_edited_record = (
            booking_inquiries_edited_record.to_dict()
            if hasattr(booking_inquiries_edited_record, "to_dict")
            else vars(booking_inquiries_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"booking_inquiries_edited_record": booking_inquiries_edited_record},
    }
    return res


async def delete_booking_inquiries_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BookingInquiries)
    query = query.filter(and_(models.BookingInquiries.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        booking_inquiries_deleted = record_to_delete.to_dict()
    else:
        booking_inquiries_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"booking_inquiries_deleted": booking_inquiries_deleted},
    }
    return res


async def get_cuisines(
    request: Request,
    db: Session,
):

    query = db.query(models.Cuisines)

    cuisines_all = query.all()
    cuisines_all = (
        [new_data.to_dict() for new_data in cuisines_all]
        if cuisines_all
        else cuisines_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cuisines_all": cuisines_all},
    }
    return res


async def get_cuisines_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Cuisines)
    query = query.filter(and_(models.Cuisines.id == id))

    cuisines_one = query.first()

    cuisines_one = (
        (
            cuisines_one.to_dict()
            if hasattr(cuisines_one, "to_dict")
            else vars(cuisines_one)
        )
        if cuisines_one
        else cuisines_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cuisines_one": cuisines_one},
    }
    return res


async def post_cuisines(
    request: Request,
    db: Session,
    raw_data: schemas.PostCuisines,
):
    name: str = raw_data.name

    record_to_be_added = {"name": name}
    new_cuisines = models.Cuisines(**record_to_be_added)
    db.add(new_cuisines)
    db.commit()
    db.refresh(new_cuisines)
    cuisines_inserted_record = new_cuisines.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cuisines_inserted_record": cuisines_inserted_record},
    }
    return res


async def put_cuisines_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCuisinesId,
):
    id: str = raw_data.id
    name: str = raw_data.name

    query = db.query(models.Cuisines)
    query = query.filter(and_(models.Cuisines.id == id))
    cuisines_edited_record = query.first()

    if cuisines_edited_record:
        for key, value in {"id": id, "name": name}.items():
            setattr(cuisines_edited_record, key, value)

        db.commit()

        db.refresh(cuisines_edited_record)

        cuisines_edited_record = (
            cuisines_edited_record.to_dict()
            if hasattr(cuisines_edited_record, "to_dict")
            else vars(cuisines_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cuisines_edited_record": cuisines_edited_record},
    }
    return res


async def delete_cuisines_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Cuisines)
    query = query.filter(and_(models.Cuisines.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        cuisines_deleted = record_to_delete.to_dict()
    else:
        cuisines_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cuisines_deleted": cuisines_deleted},
    }
    return res


async def delete_locations_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Locations)
    query = query.filter(and_(models.Locations.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        locations_deleted = record_to_delete.to_dict()
    else:
        locations_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"locations_deleted": locations_deleted},
    }
    return res


async def put_professionals_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProfessionalsId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    category: str = raw_data.category
    rating: float = raw_data.rating
    salary: Union[int, float] = raw_data.salary
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Professionals)
    query = query.filter(and_(models.Professionals.id == id))
    professionals_edited_record = query.first()

    if professionals_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "rating": rating,
            "salary": salary,
            "category": category,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(professionals_edited_record, key, value)

        db.commit()

        db.refresh(professionals_edited_record)

        professionals_edited_record = (
            professionals_edited_record.to_dict()
            if hasattr(professionals_edited_record, "to_dict")
            else vars(professionals_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"professionals_edited_record": professionals_edited_record},
    }
    return res


async def delete_professionals_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Professionals)
    query = query.filter(and_(models.Professionals.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        professionals_deleted = record_to_delete.to_dict()
    else:
        professionals_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"professionals_deleted": professionals_deleted},
    }
    return res


async def put_professional_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProfessionalProfilesId,
):
    id: str = raw_data.id
    professional_id: Union[int, float] = raw_data.professional_id
    photo_url: str = raw_data.photo_url
    is_verified: Union[int, float] = raw_data.is_verified
    salary_min: Union[int, float] = raw_data.salary_min
    salary_max: Union[int, float] = raw_data.salary_max
    experience_years: Union[int, float] = raw_data.experience_years
    bio: str = raw_data.bio
    availability_status: str = raw_data.availability_status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ProfessionalProfiles)
    query = query.filter(and_(models.ProfessionalProfiles.id == id))
    professional_profiles_edited_record = query.first()

    if professional_profiles_edited_record:
        for key, value in {
            "id": id,
            "bio": bio,
            "photo_url": photo_url,
            "salary_max": salary_max,
            "salary_min": salary_min,
            "is_verified": is_verified,
            "created_at_dt": created_at_dt,
            "professional_id": professional_id,
            "experience_years": experience_years,
            "availability_status": availability_status,
        }.items():
            setattr(professional_profiles_edited_record, key, value)

        db.commit()

        db.refresh(professional_profiles_edited_record)

        professional_profiles_edited_record = (
            professional_profiles_edited_record.to_dict()
            if hasattr(professional_profiles_edited_record, "to_dict")
            else vars(professional_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "professional_profiles_edited_record": professional_profiles_edited_record
        },
    }
    return res


async def delete_professional_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProfessionalProfiles)
    query = query.filter(and_(models.ProfessionalProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        professional_profiles_deleted = record_to_delete.to_dict()
    else:
        professional_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"professional_profiles_deleted": professional_profiles_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """OIr-FJx2T_yfS-R5ziVcUdNf4HaG0h7qAEOTgH62sO8=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res
