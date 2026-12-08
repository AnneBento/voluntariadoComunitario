"""
Testes para RF07 - Busca de Oportunidades e Consulta Pública de Organizações
"""
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import date, time
import sys
import os

# Adicionar o diretório pai ao path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from main import app, get_db
from database import Base
import models

# Configurar banco de dados de teste em memória
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Criar todas as tabelas
Base.metadata.create_all(bind=engine)


def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


def setup_test_data():
    """Cria dados de teste no banco"""
    db = TestingSessionLocal()
    
    # Limpar dados existentes
    db.query(models.Participacao).delete()
    db.query(models.Inscricao).delete()
    db.query(models.Oportunidade).delete()
    db.query(models.Organizacao).delete()
    db.query(models.Voluntario).delete()
    db.commit()
    
    # Criar organizações
    org1 = models.Organizacao(
        nome="ONG Esperança",
        descricao="Ajudando comunidades",
        email_contato="contato@esperanca.org",
        telefone="11999999999",
        identificacao_institucional="12.345.678/0001-90"
    )
    org2 = models.Organizacao(
        nome="Instituto Solidário",
        descricao="Educação para todos",
        email_contato="contato@solidario.org",
        telefone="11988888888",
        identificacao_institucional="98.765.432/0001-10"
    )
    db.add(org1)
    db.add(org2)
    db.commit()
    db.refresh(org1)
    db.refresh(org2)
    
    # Criar oportunidades variadas
    oportunidades = [
        models.Oportunidade(
            titulo="Distribuição de alimentos",
            descricao="Ajudar na distribuição de cestas básicas",
            tipo_atividade="Assistência Social",
            local="São Paulo",
            data_atividade=date(2024, 12, 15),
            horario=time(9, 0),
            vagas_totais=10,
            status="ABERTA",
            organizacao_id=org1.id
        ),
        models.Oportunidade(
            titulo="Aulas de reforço escolar",
            descricao="Ensinar matemática para crianças",
            tipo_atividade="Educação",
            local="Rio de Janeiro",
            data_atividade=date(2024, 12, 20),
            horario=time(14, 0),
            vagas_totais=5,
            status="ABERTA",
            organizacao_id=org2.id
        ),
        models.Oportunidade(
            titulo="Limpeza de praias",
            descricao="Recolher lixo nas praias da região",
            tipo_atividade="Meio Ambiente",
            local="Santos",
            data_atividade=date(2024, 12, 25),
            horario=time(8, 0),
            vagas_totais=20,
            status="ABERTA",
            organizacao_id=org1.id
        ),
        models.Oportunidade(
            titulo="Apoio a idosos",
            descricao="Companhia e assistência para idosos",
            tipo_atividade="Assistência Social",
            local="São Paulo",
            data_atividade=date(2025, 1, 10),
            horario=time(10, 0),
            vagas_totais=8,
            status="ABERTA",
            organizacao_id=org2.id
        ),
        models.Oportunidade(
            titulo="Campanha de vacinação",
            descricao="Apoio logístico em campanha de vacinação",
            tipo_atividade="Saúde",
            local="São Paulo",
            data_atividade=date(2024, 12, 18),
            horario=time(7, 0),
            vagas_totais=15,
            status="ENCERRADA",
            organizacao_id=org1.id
        ),
    ]
    
    for opp in oportunidades:
        db.add(opp)
    
    db.commit()
    db.close()


def test_buscar_oportunidades_por_palavra_chave():
    """Testa busca por palavra-chave no título ou descrição"""
    setup_test_data()
    
    # Buscar por "alimentos"
    response = client.get("/buscar/oportunidades?palavra_chave=alimentos")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert "alimentos" in data[0]["titulo"].lower()
    
    # Buscar por "reforço" (na descrição)
    response = client.get("/buscar/oportunidades?palavra_chave=matemática")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert "matemática" in data[0]["descricao"].lower()


def test_buscar_oportunidades_por_titulo():
    """Testa busca parcial por título"""
    setup_test_data()
    
    response = client.get("/buscar/oportunidades?titulo=Limpeza")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert "Limpeza" in data[0]["titulo"]


def test_buscar_oportunidades_por_tipo_atividade():
    """Testa filtro por categoria"""
    setup_test_data()
    
    response = client.get("/buscar/oportunidades?tipo_atividade=Assistência Social")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    for item in data:
        assert item["tipo_atividade"] == "Assistência Social"


def test_buscar_oportunidades_por_local():
    """Testa filtro por cidade/bairro"""
    setup_test_data()
    
    response = client.get("/buscar/oportunidades?local=São Paulo")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 3
    for item in data:
        assert item["local"] == "São Paulo"


def test_buscar_oportunidades_por_organizacao():
    """Testa filtro por ID de organização"""
    setup_test_data()
    
    # Pegar o ID da primeira organização
    db = TestingSessionLocal()
    org1 = db.query(models.Organizacao).filter(
        models.Organizacao.identificacao_institucional == "12.345.678/0001-90"
    ).first()
    db.close()
    
    response = client.get(f"/buscar/oportunidades?organizacao_id={org1.id}")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 3
    for item in data:
        assert item["organizacao_id"] == org1.id


def test_buscar_oportunidades_por_periodo():
    """Testa filtro por período (data_inicio e data_fim)"""
    setup_test_data()
    
    # Buscar entre 2024-12-15 e 2024-12-25
    response = client.get("/buscar/oportunidades?data_inicio=2024-12-15&data_fim=2024-12-25")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 3  # Distribuição, Aulas, Limpeza
    
    # Verificar validação: data_inicio > data_fim deve dar erro
    response = client.get("/buscar/oportunidades?data_inicio=2024-12-25&data_fim=2024-12-15")
    assert response.status_code == 400
    assert "data de início não pode ser posterior" in response.json()["detail"]


def test_buscar_oportunidades_sem_filtros():
    """Testa busca sem filtros (retorna todas)"""
    setup_test_data()
    
    response = client.get("/buscar/oportunidades")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 5


def test_buscar_organizacoes_por_nome():
    """Testa consulta pública de organizações por nome"""
    setup_test_data()
    
    response = client.get("/buscar/organizacoes?nome=Esperança")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert "Esperança" in data[0]["nome"]


def test_buscar_organizacoes_por_tipo_atividade():
    """Testa consulta de organizações que oferecem um tipo de atividade"""
    setup_test_data()
    
    response = client.get("/buscar/organizacoes?tipo_atividade=Educação")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["nome"] == "Instituto Solidário"


def test_buscar_organizacoes_sem_filtros():
    """Testa consulta de organizações sem filtros (retorna todas)"""
    setup_test_data()
    
    response = client.get("/buscar/organizacoes")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2


def test_resposta_sem_informacoes_restritas():
    """Verifica que as respostas não expõem informações restritas (senhas)"""
    setup_test_data()
    
    response = client.get("/buscar/oportunidades")
    assert response.status_code == 200
    data = response.json()
    
    # Verificar que não há campos sensíveis expostos
    for item in data:
        assert "senha" not in item
        assert "senha_hash" not in item
    
    response = client.get("/buscar/organizacoes")
    assert response.status_code == 200
    data = response.json()
    
    for item in data:
        assert "senha" not in item
        assert "senha_hash" not in item


if __name__ == "__main__":
    print("Executando testes RF07...")
    
    print("\n1. Teste: Busca por palavra-chave")
    test_buscar_oportunidades_por_palavra_chave()
    print("✓ Passou")
    
    print("\n2. Teste: Busca por título")
    test_buscar_oportunidades_por_titulo()
    print("✓ Passou")
    
    print("\n3. Teste: Busca por tipo de atividade")
    test_buscar_oportunidades_por_tipo_atividade()
    print("✓ Passou")
    
    print("\n4. Teste: Busca por local")
    test_buscar_oportunidades_por_local()
    print("✓ Passou")
    
    print("\n5. Teste: Busca por organização")
    test_buscar_oportunidades_por_organizacao()
    print("✓ Passou")
    
    print("\n6. Teste: Busca por período")
    test_buscar_oportunidades_por_periodo()
    print("✓ Passou")
    
    print("\n7. Teste: Busca sem filtros")
    test_buscar_oportunidades_sem_filtros()
    print("✓ Passou")
    
    print("\n8. Teste: Busca organizações por nome")
    test_buscar_organizacoes_por_nome()
    print("✓ Passou")
    
    print("\n9. Teste: Busca organizações por tipo de atividade")
    test_buscar_organizacoes_por_tipo_atividade()
    print("✓ Passou")
    
    print("\n10. Teste: Busca organizações sem filtros")
    test_buscar_organizacoes_sem_filtros()
    print("✓ Passou")
    
    print("\n11. Teste: Resposta sem informações restritas")
    test_resposta_sem_informacoes_restritas()
    print("✓ Passou")
    
    print("\n✅ Todos os testes passaram!")
