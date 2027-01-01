
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import re

from requirement_analyzer import analyze_request
from report import generate_project_brief
from conflict_detector import detect_conflicts


app = FastAPI(title="FixFlow API")


# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "https://fix-flow-lilac.vercel.app"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request models
class ProjectRequest(BaseModel):
    project_request: str


class RefineRequest(BaseModel):
    project_request: str
    answers: dict[str, str] = Field(default_factory=dict)


class BriefRequest(BaseModel):
    project_request: str
    answers: dict[str, str] = Field(default_factory=dict)


# Validate project description
def validate_project_request(project_request: str):

    if not project_request.strip():
        raise HTTPException(
            status_code=400,
            detail="Project description cannot be empty."
        )

    if len(project_request) > 5000:
        raise HTTPException(
            status_code=400,
            detail="Project description must not exceed 5000 characters."
        )


# Clean client answers
def clean_client_answers(answers):

    return {
        question.strip(): answer.strip()
        for question, answer in answers.items()
        if question.strip() and answer.strip()
    }


# Identify which unclear points have been answered
def find_resolved_unclear_points(unclear_points, answers):

    resolved = []

    for unclear in unclear_points:

        unclear_lower = unclear.lower()

        for question, answer in answers.items():

            question_lower = question.lower()

            if unclear_lower in question_lower:
                if len(answer.strip()) >= 3:
                    resolved.append(unclear)
                    break

            match = re.search(
                r"""term ['"]([^'"]+)['"]""",
                unclear_lower
            )

            if match:
                vague_word = match.group(1)

                if vague_word in question_lower and len(answer.strip()) >= 3:
                    resolved.append(unclear)
                    break

    return resolved


# Prepare combined and refined analysis
def prepare_refined_data(project_request, answers):

    clean_answers = clean_client_answers(answers)

    original_analysis = analyze_request(project_request)

    clarification_text = "\n".join(clean_answers.values())

    combined_request = project_request

    if clarification_text:
        combined_request += "\n" + clarification_text

    refined_analysis = analyze_request(combined_request)

    resolved_unclear = find_resolved_unclear_points(
        original_analysis.get("unclear_points", []),
        clean_answers
    )

    remaining_unclear = [
        point
        for point in refined_analysis.get("unclear_points", [])
        if point not in resolved_unclear
    ]

    refined_analysis["unclear_points"] = remaining_unclear

    refined_questions = []

    for question in refined_analysis.get("client_questions", []):

        is_resolved = any(
            unclear.lower() in question.lower()
            for unclear in resolved_unclear
        )

        if not is_resolved:
            refined_questions.append(question)

    refined_analysis["client_questions"] = refined_questions

    refined_analysis["completeness_score"] = sum(
        refined_analysis.get("category_scores", {}).values()
    )

    refined_analysis["completeness_percentage"] = (
        refined_analysis["completeness_score"]
    )

    return {
        "original_analysis": original_analysis,
        "refined_analysis": refined_analysis,
        "client_answers": clean_answers,
        "resolved_unclear_points": resolved_unclear
    }


# Home route
@app.get("/")
def home():

    return {
        "message": "Welcome to FixFlow",
        "status": "running"
    }


# Analyze project requirements
@app.post("/analyze")
def analyze_project(request: ProjectRequest):

    validate_project_request(request.project_request)

    results = analyze_request(request.project_request)

    return {
        "success": True,
        "project_request": request.project_request,
        "analysis": results
    }


# Refine requirements
@app.post("/refine")
def refine_project(request: RefineRequest):

    validate_project_request(request.project_request)

    refined_data = prepare_refined_data(
        request.project_request,
        request.answers
    )

    return {
        "success": True,
        "project_request": request.project_request,
        "original_analysis": refined_data["original_analysis"],
        "refined_analysis": refined_data["refined_analysis"],
        "client_answers": refined_data["client_answers"],
        "resolved_unclear_points": refined_data["resolved_unclear_points"],
        "message": "Requirements refined using client clarifications."
    }


# Generate structured project brief
@app.post("/generate-brief")
def create_project_brief(request: BriefRequest):

    validate_project_request(request.project_request)

    refined_data = prepare_refined_data(
        request.project_request,
        request.answers
    )

    brief = generate_project_brief(
        request.project_request,
        refined_data["refined_analysis"],
        refined_data["client_answers"]
    )

    brief["resolved_unclear_points"] = (
        refined_data["resolved_unclear_points"]
    )

    return {
        "success": True,
        "message": "Project brief generated successfully.",
        "project_brief": brief,
        "client_answers": refined_data["client_answers"]
    }


# Detect conflicting requirements
@app.post("/detect-conflicts")
def detect_project_conflicts(request: ProjectRequest):

    validate_project_request(request.project_request)

    conflicts = detect_conflicts(request.project_request)

    return {
        "success": True,
        "total_conflicts": len(conflicts),
        "has_conflicts": len(conflicts) > 0,
        "conflicts": conflicts,
        "message": (
            "Potential requirement conflicts detected."
            if conflicts
            else "No conflicts detected by the current rules."
        )
    }
