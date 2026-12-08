from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import hashlib

import models
import schemas
from database import engine, get_db

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="API Voluntariado Comunitário")


def hash_senha(senha: str) -> str:
    return hashlib.sha256(senha.encode()).hexdigest()


# ROTA AUXILIAR (Para conseguires cadastrar oportunidades e testar)
@app.post("/oportunidades/")
def criar_oportunidade_teste(oportunidade: schemas.OportunidadeCreate, db: Session = Depends(get_db)):
    nova = models.Oportunidade(
        titulo=oportunidade.titulo,
        vagas_totais=oportunidade.vagas_totais,
        status="ABERTA"
    )
    db.add(nova)
    db.commit()
    db.refresh(nova)
    return nova



# Parte do Mateus: RF01, RF02 + Delete/List
# CREATE - RF01: Cadastrar voluntário
@app.post("/voluntarios/", response_model=schemas.VoluntarioResponse, status_code=status.HTTP_201_CREATED, tags=["Mateus"])
def cadastrar_voluntario(voluntario: schemas.VoluntarioCreate, db: Session = Depends(get_db)):
    # RN01: E-mail único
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

# READ (Listar todos)
@app.get("/voluntarios/", response_model=List[schemas.VoluntarioResponse], tags=["Mateus"])
def listar_voluntarios(db: Session = Depends(get_db)):
    return db.query(models.Voluntario).all()

# READ (Consultar por ID) - RF02
@app.get("/voluntarios/{voluntario_id}", response_model=schemas.VoluntarioResponse, tags=["Mateus"])
def consultar_voluntario(voluntario_id: int, db: Session = Depends(get_db)):
    voluntario = db.query(models.Voluntario).filter(models.Voluntario.id == voluntario_id).first()
    if not voluntario:
        raise HTTPException(status_code=404, detail="Voluntário não encontrado.")
    return voluntario

# UPDATE - RF02: Atualizar cadastro de voluntário
@app.put("/voluntarios/{voluntario_id}", response_model=schemas.VoluntarioResponse, tags=["Mateus"])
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

# DELETE - Excluir voluntário (Completa o CRUD)
@app.delete("/voluntarios/{voluntario_id}", tags=["Mateus"])
def excluir_voluntario(voluntario_id: int, db: Session = Depends(get_db)):
    voluntario = db.query(models.Voluntario).filter(models.Voluntario.id == voluntario_id).first()
    if not voluntario:
        raise HTTPException(status_code=404, detail="Voluntário não encontrado.")
    db.delete(voluntario)
    db.commit()
    return {"mensagem": "Voluntário removido com sucesso."}



# CRUD DE INSCRIÇÕES E VAGAS (Mateus: RF05, RF11, RF18 | Crislaynne: RF12, RF13, RF17)
# Função auxiliar para calcular vagas disponíveis (RF17 / RN08)
def calcular_vagas_disponiveis(oportunidade: models.Oportunidade, db: Session) -> int:
    inscricoes_ocupando = db.query(models.Inscricao).filter(
        models.Inscricao.oportunidade_id == oportunidade.id,
        models.Inscricao.status.in_(["ATIVA", "APROVADA"])
    ).count()
    return max(0, oportunidade.vagas_totais - inscricoes_ocupando)



# RF17: Consultar quantidade de vagas disponíveis
@app.get("/oportunidades/{oportunidade_id}/vagas", tags=["Crislaynne"])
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

# CREATE - RF05: Realizar inscrição em oportunidade
@app.post("/inscricoes/", response_model=schemas.InscricaoResponse, status_code=status.HTTP_201_CREATED, tags=["Crislaynne"])
def realizar_inscricao(inscricao: schemas.InscricaoCreate, db: Session = Depends(get_db)):
    voluntario = db.query(models.Voluntario).filter(models.Voluntario.id == inscricao.voluntario_id).first()
    if not voluntario:
        raise HTTPException(status_code=404, detail="Voluntário não encontrado.")

    oportunidade = db.query(models.Oportunidade).filter(models.Oportunidade.id == inscricao.oportunidade_id).first()
    if not oportunidade:
        raise HTTPException(status_code=404, detail="Oportunidade não encontrada.")

    # RN06 e RN09: Oportunidade aberta e com vagas
    if oportunidade.status != "ABERTA":
        raise HTTPException(status_code=400, detail="Esta oportunidade está encerrada para inscrições.")
    if calcular_vagas_disponiveis(oportunidade, db) <= 0:
        raise HTTPException(status_code=400, detail="Não há vagas disponíveis para esta oportunidade.")

    # RN07: Impedir inscrição duplicada ativa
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

# READ - RF18: Consultar inscrições de um voluntário
@app.get("/voluntarios/{voluntario_id}/inscricoes", response_model=List[schemas.InscricaoResponse], tags=["Mateus"])
def consultar_inscricoes_voluntario(voluntario_id: int, db: Session = Depends(get_db)):
    return db.query(models.Inscricao).filter(models.Inscricao.voluntario_id == voluntario_id).all()

# READ - RF11: Consultar voluntários inscritos em uma oportunidade
@app.get("/oportunidades/{oportunidade_id}/inscritos", tags=["Crislaynne"])
def consultar_inscritos_oportunidade(oportunidade_id: int, db: Session = Depends(get_db)):
    inscricoes = db.query(models.Inscricao).filter(models.Inscricao.oportunidade_id == oportunidade_id).all()
    resultado = []
    for insc in inscricoes:
        # RN18: Exibe apenas dados necessários, sem expor senha/dados sensíveis
        resultado.append({
            "inscricao_id": insc.id,
            "status_inscricao": insc.status,
            "data_inscricao": insc.data_inscricao,
            "voluntario_id": insc.voluntario.id,
            "nome_voluntario": insc.voluntario.nome_completo,
            "email_contato": insc.voluntario.email
        })
    return resultado



# UPDATE - RF12: Atualizar situação de inscrição
@app.patch("/inscricoes/{inscricao_id}/status", response_model=schemas.InscricaoResponse, tags=["Crislaynne"])
def atualizar_situacao_inscricao(inscricao_id: int, dados: schemas.InscricaoStatusUpdate, db: Session = Depends(get_db)):
    estados_permitidos = ["ATIVA", "APROVADA", "CANCELADA", "RECUSADA"]
    novo_status = dados.status.upper()

    # RN14: Validar estados permitidos
    if novo_status not in estados_permitidos:
        raise HTTPException(status_code=400, detail=f"Status inválido. Use um de: {estados_permitidos}")

    inscricao = db.query(models.Inscricao).filter(models.Inscricao.id == inscricao_id).first()
    if not inscricao:
        raise HTTPException(status_code=404, detail="Inscrição não encontrada.")

    # Se for reativar/aprovar uma inscrição que estava cancelada, checa se ainda há vaga
    if novo_status in ["ATIVA", "APROVADA"] and inscricao.status not in ["ATIVA", "APROVADA"]:
        if calcular_vagas_disponiveis(inscricao.oportunidade, db) <= 0:
            raise HTTPException(status_code=400, detail="Não há vagas disponíveis para reativar/aprovar esta inscrição.")

    inscricao.status = novo_status
    db.commit()
    db.refresh(inscricao)
    return inscricao

# DELETE LÓGICO - RF13: Cancelar inscrição em oportunidade
@app.patch("/inscricoes/{inscricao_id}/cancelar", response_model=schemas.InscricaoResponse, tags=["Crislaynne"])
def cancelar_inscricao(inscricao_id: int, db: Session = Depends(get_db)):
    inscricao = db.query(models.Inscricao).filter(models.Inscricao.id == inscricao_id).first()
    if not inscricao:
        raise HTTPException(status_code=404, detail="Inscrição não encontrada.")

    # RN10: Atualiza para CANCELADA sem excluir do banco para preservar o histórico
    inscricao.status = "CANCELADA"
    db.commit()
    db.refresh(inscricao)
    return inscricao



# CRUD DE PARTICIPAÇÕES (Sua Parte: RF14, RF15)
# CREATE - RF14: Registrar participação em atividade
@app.post("/participacoes/", response_model=schemas.ParticipacaoResponse, status_code=status.HTTP_201_CREATED, tags=["Crislaynne"])
def registrar_participacao(dados: schemas.ParticipacaoCreate, db: Session = Depends(get_db)):
    # RN15: Deve estar associado a uma inscrição existente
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

# READ - RF15: Consultar histórico de participações de um voluntário
@app.get("/voluntarios/{voluntario_id}/participacoes", tags=["Crislaynne"])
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
            "status_participacao": p.status,  # Diferencia CONCLUIDA de PENDENTE (RF15)
            "horas_realizadas": p.horas_realizadas
        }
        for p in participacoes
    ]