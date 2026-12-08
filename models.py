from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base


class Voluntario(Base):
    __tablename__ = "voluntarios"

    id = Column(Integer, primary_key=True, index=True)
    nome_completo = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    telefone = Column(String, nullable=True)
    senha_hash = Column(String, nullable=False)

    inscricoes = relationship("Inscricao", back_populates="voluntario")


class Oportunidade(Base):
    __tablename__ = "oportunidades"

    id = Column(Integer, primary_key=True, index=True)
    titulo = Column(String, nullable=False)
    vagas_totais = Column(Integer, nullable=False)
    status = Column(String, default="ABERTA", nullable=False)

    inscricoes = relationship("Inscricao", back_populates="oportunidade")


class Inscricao(Base):
    __tablename__ = "inscricoes"

    id = Column(Integer, primary_key=True, index=True)
    voluntario_id = Column(Integer, ForeignKey("voluntarios.id"), nullable=False)
    oportunidade_id = Column(Integer, ForeignKey("oportunidades.id"), nullable=False)
    data_inscricao = Column(DateTime, default=datetime.utcnow, nullable=False)
    status = Column(String, default="ATIVA", nullable=False)

    voluntario = relationship("Voluntario", back_populates="inscricoes")
    oportunidade = relationship("Oportunidade", back_populates="inscricoes")
    participacao = relationship("Participacao", back_populates="inscricao", uselist=False)


class Participacao(Base):
    __tablename__ = "participacoes"

    id = Column(Integer, primary_key=True, index=True)
    inscricao_id = Column(Integer, ForeignKey("inscricoes.id"), unique=True, nullable=False)
    data_atividade = Column(DateTime, default=datetime.utcnow, nullable=False)
    status = Column(String, default="CONCLUIDA", nullable=False)
    horas_realizadas = Column(Float, default=0.0, nullable=False)

    inscricao = relationship("Inscricao", back_populates="participacao")