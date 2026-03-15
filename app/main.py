# app/main.py
from fastapi import FastAPI, Depends, HTTPException
from app.schemas.biometrics import PatientBiometrics
from app.agents.orchestrator import HealthAgentOrchestrator, DiagnosticAssessment
from app.core.config import settings

app = FastAPI(title=settings.PROJECT_NAME, version="0.1.0")

# Dependency Injection функция
def get_orchestrator() -> HealthAgentOrchestrator:
    return HealthAgentOrchestrator()

@app.post("/api/v1/analyze", response_model=DiagnosticAssessment)
async def analyze_biometrics(
    data: PatientBiometrics,
    agent: HealthAgentOrchestrator = Depends(get_orchestrator)
):
    """
    Эндпоинт анализа состояния здоровья.
    """
    try:
        # Асинхронный вызов агента
        result = await agent.analyze(data)
        return result
    except Exception as e:
        # Перехват ошибок LLM (например, неверный API ключ)
        raise HTTPException(status_code=503, detail=f"LLM Service Error: {str(e)}")

@app.get("/health")
async def health_check():
    return {"status": "healthy", "env": settings.ENVIRONMENT}