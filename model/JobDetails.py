# ============================================================
# 1. Pydantic Schema
# ============================================================
from typing import Optional

from pydantic import BaseModel, Field


class JobDetails(BaseModel):
    is_job_posting: bool = Field(
        description="Whether the webpage contains a specific job posting."
    )

    confidence: float = Field(
        description="Confidence score between 0 and 1."
    )

    job_title: Optional[str] = Field(
        default=None,
        description="Title of the job."
    )

    company: Optional[str] = Field(
        default=None,
        description="Company hiring for this role."
    )

    location: Optional[str] = Field(
        default=None,
        description="Job location, including remote/hybrid if mentioned."
    )

    employment_type: Optional[str] = Field(
        default=None,
        description="Full-time, part-time, contract, internship, etc."
    )

    experience: Optional[str] = Field(
        default=None,
        description="Required years of experience or experience level."
    )

    seniority_level: Optional[str] = Field(
        default=None,
        description="Junior, mid-level, senior, lead, manager, etc."
    )

    job_description: Optional[str] = Field(
        default=None,
        description="Overview or summary of the role."
    )

    responsibilities: list[str] = Field(
        default_factory=list,
        description="Responsibilities and duties of the role."
    )

    what_you_will_do: list[str] = Field(
        default_factory=list,
        description="Tasks described as what the candidate will do."
    )

    required_qualifications: list[str] = Field(
        default_factory=list,
        description="Mandatory qualifications and requirements."
    )

    preferred_qualifications: list[str] = Field(
        default_factory=list,
        description="Preferred or nice-to-have qualifications."
    )

    technical_skills: list[str] = Field(
        default_factory=list,
        description="Programming languages, frameworks, databases, cloud, etc."
    )

    soft_skills: list[str] = Field(
        default_factory=list,
        description="Communication, leadership, collaboration, etc."
    )

    tools_and_technologies: list[str] = Field(
        default_factory=list,
        description="Tools, platforms, systems, and technologies mentioned."
    )

    job_url: Optional[str] = Field(
        default=None,
        description="URL of the original job posting."
    )

    extraction_notes: Optional[str] = Field(
        default=None,
        description="Issues, missing details, or extraction caveats."
    )


