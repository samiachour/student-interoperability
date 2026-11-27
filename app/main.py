from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from app.database import create_database, SessionLocal
from app.rest.routes.api import router
from app.graphql.schema import graphql_router
from app.models.student import Student
from app.models.subject import Subject
from app.models.grade import Grade

app = FastAPI(title="Student Interoperability", version="1.0")
app.include_router(router)
app.include_router(graphql_router, prefix="/graphql")
app.mount("/static", StaticFiles(directory="frontend/static"), name="static")
templates = Jinja2Templates(directory="frontend/templates")


@app.on_event("startup")
def startup():
    create_database()


@app.get("/")
def dashboard(request: Request):
    with SessionLocal() as db:
        averages = [g.note for g in db.query(Grade).all()]
        context = {
            "students": db.query(Student).count(),
            "subjects": db.query(Subject).count(),
            "grades": len(averages),
            "average": round(sum(averages) / len(averages), 2) if averages else None,
            "latest_students": db.query(Student).order_by(Student.id.desc()).limit(5).all(),
        }
    return templates.TemplateResponse(request, "dashboard.html", context)


@app.get("/{page}")
def page(request: Request, page: str):
    allowed = {"students", "subjects", "grades", "results", "rest", "grpc", "graphql", "interoperability"}
    if page not in allowed:
        return templates.TemplateResponse(request, "404.html", {"page": page}, status_code=404)
    return templates.TemplateResponse(request, f"{page}.html", {})
