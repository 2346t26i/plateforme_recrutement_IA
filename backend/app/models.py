import uuid
from sqlalchemy import Column, String, Integer, ForeignKey, Text, Float, DateTime, ARRAY
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from .database import Base

class User(Base):
    __tablename__ = "user"
    # Utilisation de default=uuid.uuid4 pour une compatibilité maximale côté Python
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String, unique=True, nullable=False)
    password = Column(String, nullable=False)
    role = Column(String)
    full_name = Column(String)

class Candidate(Base):
    __tablename__ = "candidate" # Conseil : reste en minuscules pour éviter les soucis de guillemets en SQL
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("user.id"), unique=True) # unique=True car 1 User = 1 Candidate
    experience_years = Column(Integer, default=0)
    education_level = Column(String)
    skills = Column(ARRAY(String), default=[])

class Recruiter(Base):
    __tablename__ = "recruiter"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("user.id"), unique=True)
    company_name = Column(String)
    company_description = Column(Text)

class Job(Base):
    __tablename__ = "job"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    recruiter_id = Column(UUID(as_uuid=True), ForeignKey("recruiter.id"))
    title = Column(String)
    description = Column(Text)
    required_skills = Column(ARRAY(String))
    min_experience = Column(Integer)

class CV(Base):
    __tablename__ = "cv"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    # Important : Pointer vers candidate.id
    candidate_id = Column(UUID(as_uuid=True), ForeignKey("candidate.id"))
    file_path = Column(String)
    raw_text = Column(Text)
    summary = Column(Text)

class Match(Base):
    __tablename__ = "match"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    cv_id = Column(UUID(as_uuid=True), ForeignKey("cv.id"))
    job_id = Column(UUID(as_uuid=True), ForeignKey("job.id"))
    score = Column(Float)
    skills_score = Column(Float)
    experience_score = Column(Float)
    education_score = Column(Float)