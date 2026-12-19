from fastapi import FastAPI

app = FastAPI(
    title="MyFirstProject API",
    version="1.0.0"
)


@app.get("/")
def read_root():
    return {
        "message": "My AI Development Environment is Ready."
    }


@app.get("/health")
def health_check():
    return {
        "status": "ok"
    }
