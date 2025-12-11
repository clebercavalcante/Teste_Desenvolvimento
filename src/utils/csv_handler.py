import csv
from typing import List, Dict
from pathlib import Path


def ler_input_csv(caminho: str = "input.csv") -> List[Dict[str, any]]:
    dados = []
    
    try:
        with open(caminho, "r", encoding="utf-8") as arquivo:
            leitor = csv.DictReader(arquivo)
            for linha in leitor:
                dados.append({
                    "municipio": linha["municipio"].strip(),
                    "populacao": int(linha["populacao"].strip())
                })
        print(f"✓ Lidos {len(dados)} municípios do arquivo {caminho}")
        return dados
    except FileNotFoundError:
        print(f"✗ Erro: Arquivo {caminho} não encontrado")
        raise
    except KeyError as e:
        print(f"✗ Erro: Coluna obrigatória não encontrada no CSV: {e}")
        raise
    except ValueError as e:
        print(f"✗ Erro ao processar dados do CSV: {e}")
        raise
    except Exception as e:
        print(f"✗ Erro inesperado ao ler CSV: {e}")
        raise


def escrever_resultado_csv(
    dados: List[Dict[str, any]], 
    caminho: str = "resultado.csv"
) -> None:
    colunas = [
        "municipio_input",
        "populacao_input",
        "municipio_ibge",
        "uf",
        "regiao",
        "id_ibge",
        "status"
    ]
    
    try:
        with open(caminho, "w", encoding="utf-8", newline="") as arquivo:
            escritor = csv.DictWriter(arquivo, fieldnames=colunas)
            escritor.writeheader()
            escritor.writerows(dados)
        print(f"✓ Arquivo {caminho} gerado com sucesso ({len(dados)} linhas)")
    except Exception as e:
        print(f"✗ Erro ao escrever arquivo CSV: {e}")
        raise

