from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import hashlib

import models
import schemas
from database import engine, get_db
from routers import busca

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="API Voluntariado Comunitário")
app.include_router(busca.router)

from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def hash_senha(senha: str) -> str:
    return hashlib.sha256(senha.encode()).hexdigest()


# Função auxiliar para calcular vagas disponíveis (RF17 / RN08)
def calcular_vagas_disponiveis(oportunidade: models.Oportunidade, db: Session) -> int:
    inscricoes_ocupando = db.query(models.Inscricao).filter(
        models.Inscricao.oportunidade_id == oportunidade.id,
        models.Inscricao.status.in_(["ATIVA", "APROVADA"])
    ).count()
    return max(0, oportunidade.vagas_totais - inscricoes_ocupando)


# --- CRUD DE ORGANIZAÇÕES (RF02) ---
@app.post("/organizacoes/", response_model=schemas.OrganizacaoResponse, status_code=status.HTTP_201_CREATED, tags=["Organizações"])
def criar_organizacao(organizacao: schemas.OrganizacaoCreate, db: Session = Depends(get_db)):
    nome_limpo = organizacao.nome.strip()
    identificador_limpo = organizacao.identificacao_institucional.strip()

    if not nome_limpo:
        raise HTTPException(status_code=400, detail="O nome da organização é obrigatório.")
    if not identificador_limpo:
        raise HTTPException(status_code=400, detail="A identificação institucional é obrigatória.")

    existente = db.query(models.Organizacao).filter(
        models.Organizacao.identificacao_institucional == identificador_limpo
    ).first()
    if existente:
        raise HTTPException(status_code=400, detail="Já existe uma organização cadastrada com esta identificação institucional.")

    nova_organizacao = models.Organizacao(
        nome=nome_limpo,
        descricao=organizacao.descricao,
        email_contato=organizacao.email_contato,
        telefone=organizacao.telefone,
        identificacao_institucional=identificador_limpo,
    )
    db.add(nova_organizacao)
    db.commit()
    db.refresh(nova_organizacao)
    return nova_organizacao


@app.get("/organizacoes/", response_model=List[schemas.OrganizacaoResponse], tags=["Organizações"])
def listar_organizacoes(db: Session = Depends(get_db)):
    return db.query(models.Organizacao).all()


@app.get("/organizacoes/{organizacao_id}", response_model=schemas.OrganizacaoResponse, tags=["Organizações"])
def consultar_organizacao(organizacao_id: int, db: Session = Depends(get_db)):
    organizacao = db.query(models.Organizacao).filter(models.Organizacao.id == organizacao_id).first()
    if not organizacao:
        raise HTTPException(status_code=404, detail="Organização não encontrada.")
    return organizacao


@app.put("/organizacoes/{organizacao_id}", response_model=schemas.OrganizacaoResponse, tags=["Organizações"])
def atualizar_organizacao(organizacao_id: int, dados: schemas.OrganizacaoUpdate, db: Session = Depends(get_db)):
    organizacao = db.query(models.Organizacao).filter(models.Organizacao.id == organizacao_id).first()
    if not organizacao:
        raise HTTPException(status_code=404, detail="Organização não encontrada.")

    if dados.identificacao_institucional is not None:
        identificador_limpo = dados.identificacao_institucional.strip()
        if not identificador_limpo:
            raise HTTPException(status_code=400, detail="A identificação institucional não pode ser vazia.")
        if identificador_limpo != organizacao.identificacao_institucional:
            duplicada = db.query(models.Organizacao).filter(
                models.Organizacao.identificacao_institucional == identificador_limpo,
                models.Organizacao.id != organizacao_id
            ).first()
            if duplicada:
                raise HTTPException(status_code=400, detail="Já existe uma organização cadastrada com esta identificação institucional.")
        organizacao.identificacao_institucional = identificador_limpo

    if dados.nome is not None:
        nome_limpo = dados.nome.strip()
        if not nome_limpo:
            raise HTTPException(status_code=400, detail="O nome da organização não pode ser vazio.")
        organizacao.nome = nome_limpo

    if dados.descricao is not None:
        organizacao.descricao = dados.descricao
    if dados.email_contato is not None:
        organizacao.email_contato = dados.email_contato
    if dados.telefone is not None:
        organizacao.telefone = dados.telefone

    db.commit()
    db.refresh(organizacao)
    return organizacao


@app.delete("/organizacoes/{organizacao_id}", tags=["Organizações"])
def remover_organizacao(organizacao_id: int, db: Session = Depends(get_db)):
    organizacao = db.query(models.Organizacao).filter(models.Organizacao.id == organizacao_id).first()
    if not organizacao:
        raise HTTPException(status_code=404, detail="Organização não encontrada.")

    possui_oportunidades = db.query(models.Oportunidade).filter(
        models.Oportunidade.organizacao_id == organizacao_id
    ).first()
    if possui_oportunidades:
        raise HTTPException(
            status_code=400,
            detail="Não é possível remover a organização pois existem oportunidades vinculadas a ela."
        )

    db.delete(organizacao)
    db.commit()
    return {"mensagem": "Organização removida com sucesso."}


# --- CRUD DE OPORTUNIDADES (RF03) ---
@app.post("/oportunidades/", response_model=schemas.OportunidadeResponse, status_code=status.HTTP_201_CREATED, tags=["Oportunidades"])
def criar_oportunidade(oportunidade: schemas.OportunidadeCreate, db: Session = Depends(get_db)):
    titulo_limpo = oportunidade.titulo.strip()
    tipo_limpo = oportunidade.tipo_atividade.strip()
    descricao_limpa = (oportunidade.descricao or "").strip() or "Atividade voluntária comunitária."

    if not titulo_limpo:
        raise HTTPException(status_code=400, detail="O título da oportunidade é obrigatório.")
    if not tipo_limpo:
        raise HTTPException(status_code=400, detail="O tipo de atividade é obrigatório.")

    organizacao = db.query(models.Organizacao).filter(
        models.Organizacao.id == oportunidade.organizacao_id
    ).first()
    if not organizacao:
        raise HTTPException(status_code=404, detail="Organização informada não encontrada.")

    nova_oportunidade = models.Oportunidade(
        titulo=titulo_limpo,
        descricao=oportunidade.descricao,
        tipo_atividade=tipo_limpo,
        local=oportunidade.local,
        data_atividade=oportunidade.data_atividade,
        horario=oportunidade.horario,
        vagas_totais=oportunidade.vagas_totais,
        status="ABERTA",
        organizacao_id=oportunidade.organizacao_id
    )
    db.add(nova_oportunidade)
    db.commit()
    db.refresh(nova_oportunidade)
    return nova_oportunidade


@app.get("/oportunidades/", response_model=List[schemas.OportunidadeResponse], tags=["Oportunidades"])
def listar_oportunidades(db: Session = Depends(get_db)):
    return db.query(models.Oportunidade).all()


@app.get("/oportunidades/{oportunidade_id}", response_model=schemas.OportunidadeResponse, tags=["Oportunidades"])
def consultar_oportunidade(oportunidade_id: int, db: Session = Depends(get_db)):
    oportunidade = db.query(models.Oportunidade).filter(models.Oportunidade.id == oportunidade_id).first()
    if not oportunidade:
        raise HTTPException(status_code=404, detail="Oportunidade não encontrada.")
    return oportunidade


@app.put("/oportunidades/{oportunidade_id}", response_model=schemas.OportunidadeResponse, tags=["Oportunidades"])
def atualizar_oportunidade(oportunidade_id: int, dados: schemas.OportunidadeUpdate, db: Session = Depends(get_db)):
    oportunidade = db.query(models.Oportunidade).filter(models.Oportunidade.id == oportunidade_id).first()
    if not oportunidade:
        raise HTTPException(status_code=404, detail="Oportunidade não encontrada.")

    if dados.organizacao_id is not None:
        organizacao = db.query(models.Organizacao).filter(models.Organizacao.id == dados.organizacao_id).first()
        if not organizacao:
            raise HTTPException(status_code=404, detail="Organização informada não encontrada.")
        oportunidade.organizacao_id = dados.organizacao_id

    if dados.vagas_totais is not None:
        inscricoes_ativas = db.query(models.Inscricao).filter(
            models.Inscricao.oportunidade_id == oportunidade_id,
            models.Inscricao.status.in_(["ATIVA", "APROVADA"])
        ).count()
        if dados.vagas_totais < inscricoes_ativas:
            raise HTTPException(
                status_code=400,
                detail=f"O total de vagas ({dados.vagas_totais}) não pode ser menor que o número de inscrições ativas ({inscricoes_ativas})."
            )
        oportunidade.vagas_totais = dados.vagas_totais

    if dados.titulo is not None:
        titulo_limpo = dados.titulo.strip()
        if not titulo_limpo:
            raise HTTPException(status_code=400, detail="O título da oportunidade não pode ser vazio.")
        oportunidade.titulo = titulo_limpo

    if dados.tipo_atividade is not None:
        tipo_limpo = dados.tipo_atividade.strip()
        if not tipo_limpo:
            raise HTTPException(status_code=400, detail="O tipo de atividade não pode ser vazio.")
        oportunidade.tipo_atividade = tipo_limpo

    if dados.descricao is not None:
        oportunidade.descricao = dados.descricao
    if dados.local is not None:
        oportunidade.local = dados.local
    if dados.data_atividade is not None:
        oportunidade.data_atividade = dados.data_atividade
    if dados.horario is not None:
        oportunidade.horario = dados.horario
    if dados.status is not None:
        oportunidade.status = dados.status.upper()

    db.commit()
    db.refresh(oportunidade)
    return oportunidade


@app.patch("/oportunidades/{oportunidade_id}/encerrar", response_model=schemas.OportunidadeResponse, tags=["Oportunidades"])
def encerrar_oportunidade(oportunidade_id: int, db: Session = Depends(get_db)):
    oportunidade = db.query(models.Oportunidade).filter(models.Oportunidade.id == oportunidade_id).first()
    if not oportunidade:
        raise HTTPException(status_code=404, detail="Oportunidade não encontrada.")

    oportunidade.status = "ENCERRADA"
    db.commit()
    db.refresh(oportunidade)
    return oportunidade


@app.delete("/oportunidades/{oportunidade_id}", response_model=schemas.OportunidadeResponse, tags=["Oportunidades"])
def encerrar_oportunidade_delete(oportunidade_id: int, db: Session = Depends(get_db)):
    oportunidade = db.query(models.Oportunidade).filter(models.Oportunidade.id == oportunidade_id).first()
    if not oportunidade:
        raise HTTPException(status_code=404, detail="Oportunidade não encontrada.")

    oportunidade.status = "ENCERRADA"
    db.commit()
    db.refresh(oportunidade)
    return oportunidade


# --- VOLUNTÁRIOS ---
@app.post("/voluntarios/", response_model=schemas.VoluntarioResponse, status_code=status.HTTP_201_CREATED, tags=["Voluntários"])
def cadastrar_voluntario(voluntario: schemas.VoluntarioCreate, db: Session = Depends(get_db)):
    existente = db.query(models.Voluntario).filter(models.Voluntario.email == voluntario.email).first()
    if existente:
        raise HTTPException(status_code=400, detail="Este e-mail já está cadastrado para outro voluntário.")

    novo_voluntario = models.Voluntario(
        nome_completo=voluntario.nome_completo,
        email=voluntario.email,
        telefone=voluntario.telefone,
        senha_hash=hash_senha(voluntario.senha)
    )
    db.add(novo_voluntario)
    db.commit()
    db.refresh(novo_voluntario)
    return novo_voluntario


@app.get("/voluntarios/", response_model=List[schemas.VoluntarioResponse], tags=["Voluntários"])
def listar_voluntarios(db: Session = Depends(get_db)):
    return db.query(models.Voluntario).all()


@app.get("/voluntarios/{voluntario_id}", response_model=schemas.VoluntarioResponse, tags=["Voluntários"])
def consultar_voluntario(voluntario_id: int, db: Session = Depends(get_db)):
    voluntario = db.query(models.Voluntario).filter(models.Voluntario.id == voluntario_id).first()
    if not voluntario:
        raise HTTPException(status_code=404, detail="Voluntário não encontrado.")
    return voluntario


@app.put("/voluntarios/{voluntario_id}", response_model=schemas.VoluntarioResponse, tags=["Voluntários"])
def atualizar_voluntario(voluntario_id: int, dados: schemas.VoluntarioUpdate, db: Session = Depends(get_db)):
    voluntario = db.query(models.Voluntario).filter(models.Voluntario.id == voluntario_id).first()
    if not voluntario:
        raise HTTPException(status_code=404, detail="Voluntário não encontrado.")

    if dados.email and dados.email != voluntario.email:
        email_em_uso = db.query(models.Voluntario).filter(models.Voluntario.email == dados.email).first()
        if email_em_uso:
            raise HTTPException(status_code=400, detail="O novo e-mail já está associado a outro cadastro.")
        voluntario.email = dados.email

    if dados.nome_completo:
        voluntario.nome_completo = dados.nome_completo
    if dados.telefone is not None:
        voluntario.telefone = dados.telefone
    if dados.senha:
        voluntario.senha_hash = hash_senha(dados.senha)

    db.commit()
    db.refresh(voluntario)
    return voluntario


@app.delete("/voluntarios/{voluntario_id}", tags=["Voluntários"])
def excluir_voluntario(voluntario_id: int, db: Session = Depends(get_db)):
    voluntario = db.query(models.Voluntario).filter(models.Voluntario.id == voluntario_id).first()
    if not voluntario:
        raise HTTPException(status_code=404, detail="Voluntário não encontrado.")
    db.delete(voluntario)
    db.commit()
    return {"mensagem": "Voluntário removido com sucesso."}


# --- INSCRIÇÕES E VAGAS ---
@app.get("/oportunidades/{oportunidade_id}/vagas", tags=["Inscrições e Vagas"])
def consultar_vagas_disponiveis(oportunidade_id: int, db: Session = Depends(get_db)):
    oportunidade = db.query(models.Oportunidade).filter(models.Oportunidade.id == oportunidade_id).first()
    if not oportunidade:
        raise HTTPException(status_code=404, detail="Oportunidade não encontrada.")

    disponiveis = calcular_vagas_disponiveis(oportunidade, db)
    return {
        "oportunidade_id": oportunidade.id,
        "titulo": oportunidade.titulo,
        "status": oportunidade.status,
        "vagas_totais": oportunidade.vagas_totais,
        "vagas_disponiveis": disponiveis if oportunidade.status == "ABERTA" else 0
    }


@app.post("/inscricoes/", response_model=schemas.InscricaoResponse, status_code=status.HTTP_201_CREATED, tags=["Inscrições e Vagas"])
def realizar_inscricao(inscricao: schemas.InscricaoCreate, db: Session = Depends(get_db)):
    voluntario = db.query(models.Voluntario).filter(models.Voluntario.id == inscricao.voluntario_id).first()
    if not voluntario:
        raise HTTPException(status_code=404, detail="Voluntário não encontrado.")

    oportunidade = db.query(models.Oportunidade).filter(models.Oportunidade.id == inscricao.oportunidade_id).first()
    if not oportunidade:
        raise HTTPException(status_code=404, detail="Oportunidade não encontrada.")

    if oportunidade.status != "ABERTA":
        raise HTTPException(status_code=400, detail="Esta oportunidade está encerrada para inscrições.")
    if calcular_vagas_disponiveis(oportunidade, db) <= 0:
        raise HTTPException(status_code=400, detail="Não há vagas disponíveis para esta oportunidade.")

    duplicada = db.query(models.Inscricao).filter(
        models.Inscricao.voluntario_id == inscricao.voluntario_id,
        models.Inscricao.oportunidade_id == inscricao.oportunidade_id,
        models.Inscricao.status.in_(["ATIVA", "APROVADA"])
    ).first()
    if duplicada:
        raise HTTPException(status_code=400, detail="O voluntário já possui uma inscrição ativa nesta oportunidade.")

    nova_inscricao = models.Inscricao(
        voluntario_id=inscricao.voluntario_id,
        oportunidade_id=inscricao.oportunidade_id,
        status="ATIVA"
    )
    db.add(nova_inscricao)
    db.commit()
    db.refresh(nova_inscricao)
    return nova_inscricao


@app.get("/voluntarios/{voluntario_id}/inscricoes", response_model=List[schemas.InscricaoResponse], tags=["Inscrições e Vagas"])
def consultar_inscricoes_voluntario(voluntario_id: int, db: Session = Depends(get_db)):
    return db.query(models.Inscricao).filter(models.Inscricao.voluntario_id == voluntario_id).all()


@app.get("/oportunidades/{oportunidade_id}/inscritos", tags=["Inscrições e Vagas"])
def consultar_inscritos_oportunidade(oportunidade_id: int, db: Session = Depends(get_db)):
    inscricoes = db.query(models.Inscricao).filter(models.Inscricao.oportunidade_id == oportunidade_id).all()
    resultado = []
    for insc in inscricoes:
        resultado.append({
            "inscricao_id": insc.id,
            "status_inscricao": insc.status,
            "data_inscricao": insc.data_inscricao,
            "voluntario_id": insc.voluntario.id,
            "nome_voluntario": insc.voluntario.nome_completo,
            "email_contato": insc.voluntario.email
        })
    return resultado


@app.patch("/inscricoes/{inscricao_id}/status", response_model=schemas.InscricaoResponse, tags=["Inscrições e Vagas"])
def atualizar_situacao_inscricao(inscricao_id: int, dados: schemas.InscricaoStatusUpdate, db: Session = Depends(get_db)):
    estados_permitidos = ["ATIVA", "APROVADA", "CANCELADA", "RECUSADA"]
    novo_status = dados.status.upper()

    if novo_status not in estados_permitidos:
        raise HTTPException(status_code=400, detail=f"Status inválido. Use um de: {estados_permitidos}")

    inscricao = db.query(models.Inscricao).filter(models.Inscricao.id == inscricao_id).first()
    if not inscricao:
        raise HTTPException(status_code=404, detail="Inscrição não encontrada.")

    if novo_status in ["ATIVA", "APROVADA"] and inscricao.status not in ["ATIVA", "APROVADA"]:
        if calcular_vagas_disponiveis(inscricao.oportunidade, db) <= 0:
            raise HTTPException(status_code=400, detail="Não há vagas disponíveis para reativar/aprovar esta inscrição.")

    inscricao.status = novo_status
    db.commit()
    db.refresh(inscricao)
    return inscricao


@app.patch("/inscricoes/{inscricao_id}/cancelar", response_model=schemas.InscricaoResponse, tags=["Inscrições e Vagas"])
def cancelar_inscricao(inscricao_id: int, db: Session = Depends(get_db)):
    inscricao = db.query(models.Inscricao).filter(models.Inscricao.id == inscricao_id).first()
    if not inscricao:
        raise HTTPException(status_code=404, detail="Inscrição não encontrada.")

    inscricao.status = "CANCELADA"
    db.commit()
    db.refresh(inscricao)
    return inscricao


# --- PARTICIPAÇÕES ---
@app.post("/participacoes/", response_model=schemas.ParticipacaoResponse, status_code=status.HTTP_201_CREATED, tags=["Participações"])
def registrar_participacao(dados: schemas.ParticipacaoCreate, db: Session = Depends(get_db)):
    inscricao = db.query(models.Inscricao).filter(models.Inscricao.id == dados.inscricao_id).first()
    if not inscricao:
        raise HTTPException(status_code=404, detail="Inscrição não encontrada.")

    if inscricao.status == "CANCELADA":
        raise HTTPException(status_code=400, detail="Não é possível registrar participação para uma inscrição cancelada.")

    ja_registrada = db.query(models.Participacao).filter(models.Participacao.inscricao_id == dados.inscricao_id).first()
    if ja_registrada:
        raise HTTPException(status_code=400, detail="Já existe um registro de participação para esta inscrição.")

    nova_participacao = models.Participacao(
        inscricao_id=dados.inscricao_id,
        status=dados.status.upper(),
        horas_realizadas=dados.horas_realizadas
    )
    db.add(nova_participacao)
    db.commit()
    db.refresh(nova_participacao)
    return nova_participacao


@app.get("/voluntarios/{voluntario_id}/participacoes", tags=["Participações"])
def consultar_historico_participacoes(voluntario_id: int, db: Session = Depends(get_db)):
    voluntario = db.query(models.Voluntario).filter(models.Voluntario.id == voluntario_id).first()
    if not voluntario:
        raise HTTPException(status_code=404, detail="Voluntário não encontrado.")

    participacoes = (
        db.query(models.Participacao)
        .join(models.Inscricao)
        .filter(models.Inscricao.voluntario_id == voluntario_id)
        .all()
    )

    return [
        {
            "participacao_id": p.id,
            "oportunidade": p.inscricao.oportunidade.titulo,
            "data_atividade": p.data_atividade,
            "status_participacao": p.status,
            "horas_realizadas": p.horas_realizadas
        }
        for p in participacoes
    ]