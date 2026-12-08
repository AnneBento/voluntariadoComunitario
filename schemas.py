from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime


# --- OPORTUNIDADE (Apoio para testes) ---
class OportunidadeCreate(BaseModel):
    titulo: str
    vagas_totais: int = Field(..., gt=0, description="Deve ser um inteiro positivo (RN05)")


# --- VOLUNTÁRIO (RF01) ---
class VoluntarioCreate(BaseModel):
    nome_completo: str
    email: EmailStr
    telefone: Optional[str] = None
    senha: str


class VoluntarioUpdate(BaseModel):
    nome_completo: Optional[str] = None
    email: Optional[EmailStr] = None
    telefone: Optional[str] = None
    senha: Optional[str] = None


class VoluntarioResponse(BaseModel):
    id: int
    nome_completo: str
    email: EmailStr
    telefone: Optional[str] = None

    class Config:
        from_attributes = True


# --- INSCRIÇÃO (RF04) ---
class InscricaoCreate(BaseModel):
    voluntario_id: int
    oportunidade_id: int


class InscricaoStatusUpdate(BaseModel):
    status: str


class InscricaoResponse(BaseModel):
    id: int
    voluntario_id: int
    oportunidade_id: int
    data_inscricao: datetime
    status: str

    class Config:
        from_attributes = True


# --- PARTICIPAÇÃO (RF05) ---
class ParticipacaoCreate(BaseModel):
    inscricao_id: int
    status: str = "CONCLUIDA"
    horas_realizadas: float = Field(0.0, ge=0, description="Não pode ser negativa (RN16)")


class ParticipacaoResponse(BaseModel):
    id: int
    inscricao_id: int
    data_atividade: datetime
    status: str
    horas_realizadas: float

    class Config:
        from_attributes = True