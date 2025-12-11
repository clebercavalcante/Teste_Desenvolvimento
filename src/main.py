import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.services.auth_service import AuthService
from src.services.ibge_service import IBGEService
from src.services.stats_service import StatsService
from src.services.api_service import APIService
from src.utils.csv_handler import ler_input_csv, escrever_resultado_csv
from src.utils.matching import buscar_municipio


def processar_municipios():
    print("="*50)
    print("PROCESSAMENTO DE DADOS DE MUNICÍPIOS")
    print("="*50 + "\n")
    
    print("1. Autenticando...")
    auth_service = AuthService()
    access_token = auth_service.get_access_token()
    
    if not access_token:
        print("✗ Falha na autenticação. Encerrando programa.")
        return False
    
    print("\n2. Lendo arquivo de entrada...")
    try:
        dados_input = ler_input_csv("input.csv")
    except Exception as e:
        print(f"✗ Erro ao ler arquivo de entrada: {e}")
        return False
    
    print("\n3. Inicializando serviços...")
    ibge_service = IBGEService()
    dados_resultado = []
    
    print("\n4. Processando municípios...")
    for i, linha_input in enumerate(dados_input, 1):
        municipio_input = linha_input["municipio"]
        populacao_input = linha_input["populacao"]
        
        print(f"  [{i}/{len(dados_input)}] Processando: {municipio_input}...", end=" ")
        
        resultado_ibge = ibge_service.buscar_municipio(
            municipio_input,
            buscar_municipio,
            populacao_input
        )
        
        linha_resultado = {
            "municipio_input": municipio_input,
            "populacao_input": populacao_input,
            "municipio_ibge": resultado_ibge.get("municipio_ibge", ""),
            "uf": resultado_ibge.get("uf", ""),
            "regiao": resultado_ibge.get("regiao", ""),
            "id_ibge": resultado_ibge.get("id_ibge", ""),
            "status": resultado_ibge.get("status", "ERRO_API")
        }
        
        dados_resultado.append(linha_resultado)
        print(f"{linha_resultado['status']}")
    
    print("\n5. Gerando arquivo de resultado...")
    try:
        escrever_resultado_csv(dados_resultado, "resultado.csv")
    except Exception as e:
        print(f"✗ Erro ao gerar arquivo de resultado: {e}")
        return False
    
    print("\n6. Calculando estatísticas...")
    stats_service = StatsService()
    estatisticas = stats_service.calcular_estatisticas(dados_resultado)
    stats_service.imprimir_estatisticas(estatisticas)
    
    print("7. Enviando estatísticas para API de correção...")
    api_service = APIService()
    resultado_api = api_service.enviar_estatisticas(estatisticas, access_token)
    
    if resultado_api:
        print("✓ Processamento concluído com sucesso!")
        return True
    else:
        print("✗ Processamento concluído, mas houve erro ao enviar para API.")
        return False


if __name__ == "__main__":
    try:
        sucesso = processar_municipios()
        sys.exit(0 if sucesso else 1)
    except KeyboardInterrupt:
        print("\n\n✗ Processamento interrompido pelo usuário.")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ Erro inesperado: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

