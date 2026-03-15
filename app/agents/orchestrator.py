# app/agents/orchestrator.py
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from pydantic import BaseModel, Field
import asyncio

from app.schemas.biometrics import PatientBiometrics
from app.core.config import settings


class DiagnosticAssessment(BaseModel):
    """
    DTO для ответа LLM. Гарантирует, что модель не выдаст "простыню" текста,
    а вернет строго структурированный JSON.
    """
    risk_level: str = Field(
        pattern="^(LOW|MEDIUM|HIGH|CRITICAL)$",
        description="Оценка уровня риска"
    )
    requires_human_doctor: bool = Field(
        description="Обязателен ли осмотр живым врачом (Human-in-the-loop)"
    )
    reasoning: str = Field(
        description="Chain-of-Thought (CoT) логическое обоснование решения агента"
    )


class HealthAgentOrchestrator:
    def __init__(self):
        # Инициализация модели с Temperature=0.1 для детерминированности (минимум креатива)
        self.llm = ChatOpenAI(
            api_key=settings.OPENAI_API_KEY.get_secret_value(),
            model="gpt-3.5-turbo",  # Дешевле и быстрее для разработки. Для прода: gpt-4-turbo
            temperature=0.1
        )
        self.parser = PydanticOutputParser(pydantic_object=DiagnosticAssessment)

        # Инженерия промпта с инструкциями по форматированию
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", "Вы — AI-ассистент врача-кардиолога. Оцените метрики пациента. "
                       "Вы НЕ ставите окончательный диагноз. "
                       "При малейшем риске требуйте осмотра врачом.\n{format_instructions}"),
            ("user", "ID: {patient_id}. Давление: {sys}/{dia}, Пульс: {hr}, "
                     "Стресс: {stress}/10. Жалобы: {symptoms}")
        ])

        # LCEL пайплайн (Декларативное объединение промпта, модели и парсера)
        self.chain = self.prompt | self.llm | self.parser

    async def analyze(self, vitals: PatientBiometrics) -> DiagnosticAssessment:
        """
        Асинхронный вызов пайплайна. O(T) сетевая задержка, где T - токены.
        """
        # 1. Ethical Override (Детерминированный Fail-Safe)
        if vitals.systolic_bp > 180 or vitals.heart_rate > 130:
            return DiagnosticAssessment(
                risk_level="CRITICAL",
                requires_human_doctor=True,
                reasoning="SYSTEM OVERRIDE: Обнаружены критические биометрические показатели. "
                          "Анализ LLM пропущен во избежание задержек. Немедленно обратитесь за медпомощью."
            )

        # 2. Обращение к LLM (Асинхронно, не блокирует Event Loop)
        assessment = await self.chain.ainvoke({
            "patient_id": str(vitals.patient_id),
            "sys": vitals.systolic_bp,
            "dia": vitals.diastolic_bp,
            "hr": vitals.heart_rate,
            "stress": vitals.stress_level,
            "symptoms": vitals.symptoms_description or "Жалоб нет",
            "format_instructions": self.parser.get_format_instructions()
        })
        return assessment