from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.routers import auth, project, task, comment
from app.core.exceptions import NotFoundError, ForbiddenError, ConflictError

app = FastAPI(title="Task Tracker API")

app.include_router(auth.router)
app.include_router(project.router)
app.include_router(task.router)
app.include_router(comment.router)


@app.exception_handler(NotFoundError)
def not_found_handler(request: Request, exc: NotFoundError):
    return JSONResponse(status_code=404, content={"detail": exc.detail})


@app.exception_handler(ForbiddenError)
def forbidden_handler(request: Request, exc: ForbiddenError):
    return JSONResponse(status_code=403, content={"detail": exc.detail})


@app.exception_handler(ConflictError)
def conflict_handler(request: Request, exc: ConflictError):
    return JSONResponse(status_code=400, content={"detail": exc.detail})


@app.get("/health")
def health_check():
    return {"status": "ok"}