from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime, date, time


# --- ORGANIZAÇÃO (RF02) ---
class OrganizacaoCreate(BaseModel):
    nome: str = Field(..., min_length=1)
    descricao: Optional[str] = None
    email_contato: EmailStr
    telefone: Optional[str] = None
    identificacao_institucional: str = Field(..., min_length=1)


class OrganizacaoUpdate(BaseModel):
    nome: Optional[str] = Field(default=None, min_length=1)
    descricao: Optional[str] = None
    email_contato: Optional[EmailStr] = None
    telefone: Optional[str] = None
    identificacao_institucional: Optional[str] = Field(default=None, min_length=1)


class OrganizacaoResponse(BaseModel):
    id: int
    nome: str
    descricao: Optional[str] = None
    email_contato: EmailStr
    telefone: Optional[str] = None
    identificacao_institucional: str

    class Config:
        from_attributes = True


# --- OPORTUNIDADE (RF03) ---
class OportunidadeCreate(BaseModel):
    titulo: str = Field(..., min_length=1)
    descricao: Optional[str] = None
    tipo_atividade: str = Field(..., min_length=1)
    local: Optional[str] = None
    data_atividade: Optional[date] = None
    horario: Optional[time] = None
    vagas_totais: int = Field(..., gt=0, description="Deve ser um inteiro positivo")
    organizacao_id: int


class OportunidadeUpdate(BaseModel):
    titulo: Optional[str] = Field(default=None, min_length=1)
    descricao: Optional[str] = None
    tipo_atividade: Optional[str] = Field(default=None, min_length=1)
    local: Optional[str] = None
    data_atividade: Optional[date] = None
    horario: Optional[time] = None
    vagas_totais: Optional[int] = Field(default=None, gt=0)
    status: Optional[str] = None
    organizacao_id: Optional[int] = None


class OportunidadeResponse(BaseModel):
    id: int
    titulo: str
    descricao: Optional[str] = None
    tipo_atividade: str
    local: Optional[str] = None
    data_atividade: Optional[date] = None
    horario: Optional[time] = None
    vagas_totais: int
    status: str
    organizacao_id: int

    class Config:
        from_attributes = True


# --- VOLUNTÁRIO ---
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


# --- INSCRIÇÃO ---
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


# --- PARTICIPAÇÃO ---
class ParticipacaoCreate(BaseModel):
    inscricao_id: int
    status: str = "CONCLUIDA"
    horas_realizadas: float = Field(0.0, ge=0, description="Não pode ser negativa")


class ParticipacaoResponse(BaseModel):
    id: int
    inscricao_id: int
    data_atividade: datetime
    status: str
    horas_realizadas: float

    class Config:
        from_attributes = True