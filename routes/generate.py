import logging

from fastapi import APIRouter, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel

from services.compiler_service import compile_latex
from services.template_service import render_template

logger = logging.getLogger(__name__)
router = APIRouter()


class Basics(BaseModel):
    name: str = ""
    email: str = ""
    phone: str = ""
    linkedin: str = ""
    summary: str = ""


class ExperienceItem(BaseModel):
    title: str = ""
    company: str = ""
    duration: str = ""
    description: str = ""


class EducationItem(BaseModel):
    year: str = ""
    degree: str = ""
    institution: str = ""


class GenerateRequest(BaseModel):
    basics: Basics
    skills: list[str] = []
    experience: list[ExperienceItem] = []
    education: list[EducationItem] = []
    certifications: list[str] = []
    template_id: str = "classic"


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@router.post("/generate")
async def generate_resume(body: GenerateRequest) -> Response:
    try:
        tex_source = render_template(body.template_id, body.model_dump())
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    pdf_bytes = await compile_latex(tex_source)
    return Response(content=pdf_bytes, media_type="application/pdf")
