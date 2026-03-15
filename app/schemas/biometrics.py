from typing import Annotated, Optional
from uuid import UUID, uuid4
from pydantic import BaseModel, Field, ConfigDict, model_validator


class PatientBiometrics(BaseModel):
    """
    DTO для валидации входных медицинских метрик перед подачей в ML-модель.
    Big O Анализ: Валидация занимает O(F), где F - количество полей, выполняется на Rust.
    """
    # Strict mode: запрет передачи лишних полей (защита от Data Poisoning)
    model_config = ConfigDict(frozen=True, extra="forbid")

    # Используем UUID для анонимизации (Кодекс этики ИИ: Защита ПДн)
    patient_id: UUID = Field(default_factory=uuid4, description="Анонимный ID пациента")

    # Жесткие границы физиологии (Annotated типы)
    systolic_bp: Annotated[int, Field(ge=70, le=250, description="Систолическое давление (верхнее)")]
    diastolic_bp: Annotated[int, Field(ge=40, le=150, description="Диастолическое давление (нижнее)")]
    heart_rate: Annotated[int, Field(ge=30, le=220, description="Пульс (уд/мин)")]

    # Психологическое состояние (для LangChain агента)
    stress_level: Annotated[int, Field(ge=1, le=10, description="Уровень стресса от 1 до 10")]
    symptoms_description: Optional[str] = Field(
        default=None,
        max_length=500,
        description="Текстовое описание симптомов для RAG/LLM анализа"
    )

    @model_validator(mode='after')
    def validate_blood_pressure_logic(self) -> 'PatientBiometrics':
        """
        Бизнес-логика: Систолическое давление не может быть ниже диастолического.
        """
        if self.systolic_bp <= self.diastolic_bp:
            raise ValueError(
                f"Логическая ошибка: Систолическое давление ({self.systolic_bp}) "
                f"должно быть больше диастолического ({self.diastolic_bp})."
            )
        return self