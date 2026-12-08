"""
Exemplo de uso das rotas RF07 - Busca de Oportunidades
Este script demonstra como usar as novas rotas de busca e consulta pública
"""
import requests
from datetime import date

# URL base da API (ajuste conforme necessário)
BASE_URL = "http://localhost:8000"


def exemplo_busca_palavra_chave():
    """Exemplo: Buscar oportunidades por palavra-chave no título ou descrição"""
    print("\n=== Busca por palavra-chave ===")
    
    response = requests.get(
        f"{BASE_URL}/buscar/oportunidades",
        params={"palavra_chave": "educação"}
    )
    
    if response.status_code == 200:
        oportunidades = response.json()
        print(f"Encontradas {len(oportunidades)} oportunidades")
        for opp in oportunidades:
            print(f"  - {opp['titulo']} ({opp['tipo_atividade']})")
    else:
        print(f"Erro: {response.status_code}")


def exemplo_busca_por_tipo():
    """Exemplo: Buscar oportunidades por categoria/tipo de atividade"""
    print("\n=== Busca por tipo de atividade ===")
    
    response = requests.get(
        f"{BASE_URL}/buscar/oportunidades",
        params={"tipo_atividade": "Educação"}
    )
    
    if response.status_code == 200:
        oportunidades = response.json()
        print(f"Encontradas {len(oportunidades)} oportunidades de Educação")
        for opp in oportunidades:
            print(f"  - {opp['titulo']} em {opp['local']}")


def exemplo_busca_por_local():
    """Exemplo: Buscar oportunidades por cidade/bairro"""
    print("\n=== Busca por local ===")
    
    response = requests.get(
        f"{BASE_URL}/buscar/oportunidades",
        params={"local": "São Paulo"}
    )
    
    if response.status_code == 200:
        oportunidades = response.json()
        print(f"Encontradas {len(oportunidades)} oportunidades em São Paulo")
        for opp in oportunidades:
            print(f"  - {opp['titulo']} ({opp['data_atividade']})")


def exemplo_busca_por_periodo():
    """Exemplo: Buscar oportunidades por período"""
    print("\n=== Busca por período ===")
    
    response = requests.get(
        f"{BASE_URL}/buscar/oportunidades",
        params={
            "data_inicio": "2024-12-01",
            "data_fim": "2024-12-31"
        }
    )
    
    if response.status_code == 200:
        oportunidades = response.json()
        print(f"Encontradas {len(oportunidades)} oportunidades em dezembro/2024")
        for opp in oportunidades:
            print(f"  - {opp['titulo']} em {opp['data_atividade']}")
    else:
        print(f"Erro: {response.status_code} - {response.json()}")


def exemplo_busca_combinada():
    """Exemplo: Buscar com múltiplos filtros combinados"""
    print("\n=== Busca combinada (local + tipo) ===")
    
    response = requests.get(
        f"{BASE_URL}/buscar/oportunidades",
        params={
            "local": "São Paulo",
            "tipo_atividade": "Assistência Social"
        }
    )
    
    if response.status_code == 200:
        oportunidades = response.json()
        print(f"Encontradas {len(oportunidades)} oportunidades")
        for opp in oportunidades:
            print(f"  - {opp['titulo']} ({opp['organizacao_id']})")


def exemplo_busca_organizacoes_por_nome():
    """Exemplo: Buscar organizações por nome"""
    print("\n=== Busca organizações por nome ===")
    
    response = requests.get(
        f"{BASE_URL}/buscar/organizacoes",
        params={"nome": "Instituto"}
    )
    
    if response.status_code == 200:
        organizacoes = response.json()
        print(f"Encontradas {len(organizacoes)} organizações")
        for org in organizacoes:
            print(f"  - {org['nome']} - {org['email_contato']}")


def exemplo_busca_organizacoes_por_atividade():
    """Exemplo: Buscar organizações que oferecem um tipo de atividade"""
    print("\n=== Busca organizações por tipo de atividade ===")
    
    response = requests.get(
        f"{BASE_URL}/buscar/organizacoes",
        params={"tipo_atividade": "Educação"}
    )
    
    if response.status_code == 200:
        organizacoes = response.json()
        print(f"Encontradas {len(organizacoes)} organizações que oferecem Educação")
        for org in organizacoes:
            print(f"  - {org['nome']}")


def exemplo_erro_validacao_periodo():
    """Exemplo: Demonstrar validação de período inválido"""
    print("\n=== Teste de validação (data_inicio > data_fim) ===")
    
    response = requests.get(
        f"{BASE_URL}/buscar/oportunidades",
        params={
            "data_inicio": "2024-12-31",
            "data_fim": "2024-12-01"
        }
    )
    
    if response.status_code == 400:
        erro = response.json()
        print(f"✓ Validação funcionou corretamente!")
        print(f"  Mensagem de erro: {erro['detail']}")
    else:
        print(f"⚠ Esperava erro 400, mas recebeu: {response.status_code}")


def exemplo_completo_fluxo_usuario():
    """
    Exemplo: Fluxo completo de um usuário buscando oportunidades
    1. Buscar organizações de interesse
    2. Buscar oportunidades de uma organização específica
    3. Filtrar por local e período
    """
    print("\n=== FLUXO COMPLETO DE USUÁRIO ===")
    
    # Passo 1: Usuário quer ajudar com educação
    print("\n1. Buscar organizações que trabalham com Educação:")
    response = requests.get(
        f"{BASE_URL}/buscar/organizacoes",
        params={"tipo_atividade": "Educação"}
    )
    
    if response.status_code == 200:
        organizacoes = response.json()
        if organizacoes:
            org = organizacoes[0]
            print(f"   Encontrada: {org['nome']} (ID: {org['id']})")
            
            # Passo 2: Ver todas as oportunidades dessa organização
            print(f"\n2. Buscar oportunidades da organização {org['nome']}:")
            response = requests.get(
                f"{BASE_URL}/buscar/oportunidades",
                params={"organizacao_id": org['id']}
            )
            
            if response.status_code == 200:
                oportunidades = response.json()
                print(f"   Encontradas {len(oportunidades)} oportunidades:")
                for opp in oportunidades:
                    print(f"   - {opp['titulo']}")
                    print(f"     Local: {opp['local']}")
                    print(f"     Data: {opp['data_atividade']}")
                    print(f"     Vagas: {opp['vagas_totais']}")
                    print()


if __name__ == "__main__":
    print("=" * 60)
    print("EXEMPLOS DE USO - RF07")
    print("=" * 60)
    print("\nCertifique-se de que a API está rodando em http://localhost:8000")
    print("e que há dados de teste no banco de dados.")
    print("\nPara rodar a API: uvicorn main:app --reload")
    
    try:
        # Testar se a API está rodando
        response = requests.get(f"{BASE_URL}/docs", timeout=2)
        if response.status_code == 200:
            print("\n✓ API está rodando!\n")
            
            # Executar exemplos
            exemplo_busca_palavra_chave()
            exemplo_busca_por_tipo()
            exemplo_busca_por_local()
            exemplo_busca_por_periodo()
            exemplo_busca_combinada()
            exemplo_busca_organizacoes_por_nome()
            exemplo_busca_organizacoes_por_atividade()
            exemplo_erro_validacao_periodo()
            exemplo_completo_fluxo_usuario()
            
            print("\n" + "=" * 60)
            print("FIM DOS EXEMPLOS")
            print("=" * 60)
        else:
            print("\n⚠ API não está respondendo corretamente")
            
    except requests.exceptions.ConnectionError:
        print("\n✗ Erro: Não foi possível conectar à API")
        print("   Certifique-se de que ela está rodando com:")
        print("   uvicorn main:app --reload")
    except Exception as e:
        print(f"\n✗ Erro inesperado: {e}")
