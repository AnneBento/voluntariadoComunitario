from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import date

import models
import schemas
from database import get_db

router = APIRouter(prefix="/buscar", tags=["Busca Pública"])


@router.get("/oportunidades", response_model=List[schemas.OportunidadeResponse])
def buscar_oportunidades(
    palavra_chave: Optional[str] = Query(None),
    titulo: Optional[str] = Query(None),
    tipo_atividade: Optional[str] = Query(None),
    local: Optional[str] = Query(None),
    organizacao_id: Optional[int] = Query(None),
    data_inicio: Optional[date] = Query(None),
    data_fim: Optional[date] = Query(None),
    db: Session = Depends(get_db)
):
    query = db.query(models.Oportunidade)
    
    if palavra_chave:
        palavra_chave_limpa = palavra_chave.strip()
        if palavra_chave_limpa:
            filtro_like = f"%{palavra_chave_limpa}%"
            query = query.filter(
                (models.Oportunidade.titulo.ilike(filtro_like)) | 
                (models.Oportunidade.descricao.ilike(filtro_like))
            )
    
    if titulo:
        titulo_limpo = titulo.strip()
        if titulo_limpo:
            query = query.filter(models.Oportunidade.titulo.ilike(f"%{titulo_limpo}%"))
    
    if tipo_atividade:
        tipo_limpo = tipo_atividade.strip()
        if tipo_limpo:
            query = query.filter(models.Oportunidade.tipo_atividade == tipo_limpo)
    
    if local:
        local_limpo = local.strip()
        if local_limpo:
            query = query.filter(models.Oportunidade.local == local_limpo)
    
    if organizacao_id:
        query = query.filter(models.Oportunidade.organizacao_id == organizacao_id)
    
    if data_inicio and data_fim:
        if data_inicio > data_fim:
            raise HTTPException(status_code=400, detail="A data de início não pode ser posterior à data de fim.")
        query = query.filter(
            models.Oportunidade.data_atividade >= data_inicio,
            models.Oportunidade.data_atividade <= data_fim
        )
    elif data_inicio:
        query = query.filter(models.Oportunidade.data_atividade >= data_inicio)
    elif data_fim:
        query = query.filter(models.Oportunidade.data_atividade <= data_fim)
    
    return query.all()


@router.get("/organizacoes", response_model=List[schemas.OrganizacaoResponse])
def buscar_organizacoes(
    nome: Optional[str] = Query(None),
    tipo_atividade: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    if tipo_atividade:
        tipo_limpo = tipo_atividade.strip()
        organizacoes = (
            db.query(models.Organizacao)
            .join(models.Oportunidade)
            .filter(models.Oportunidade.tipo_atividade == tipo_limpo)
            .distinct()
            .all()
        )
        return organizacoes
    
    if nome:
        nome_limpo = nome.strip()
        return db.query(models.Organizacao).filter(
            models.Organizacao.nome.ilike(f"%{nome_limpo}%")
        ).all()
    
    return db.query(models.Organizacao).all()
