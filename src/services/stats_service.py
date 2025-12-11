from typing import Dict, List
from collections import defaultdict


class StatsService:
    @staticmethod
    def calcular_estatisticas(dados: List[Dict[str, any]]) -> Dict[str, any]:
        total_municipios = len(dados)
        total_ok = 0
        total_nao_encontrado = 0
        total_erro_api = 0
        pop_total_ok = 0
        
        populacoes_por_regiao = defaultdict(list)
        
        for linha in dados:
            status = linha.get("status", "")
            populacao = int(linha.get("populacao_input", 0))
            regiao = linha.get("regiao", "")
            
            if status == "OK":
                total_ok += 1
                pop_total_ok += populacao
                if regiao:
                    populacoes_por_regiao[regiao].append(populacao)
            elif status == "NAO_ENCONTRADO":
                total_nao_encontrado += 1
            elif status == "ERRO_API":
                total_erro_api += 1
        
        medias_por_regiao = {}
        for regiao, populacoes in populacoes_por_regiao.items():
            if populacoes:
                media = sum(populacoes) / len(populacoes)
                medias_por_regiao[regiao] = round(media, 2)
        
        return {
            "total_municipios": total_municipios,
            "total_ok": total_ok,
            "total_nao_encontrado": total_nao_encontrado,
            "total_erro_api": total_erro_api,
            "pop_total_ok": pop_total_ok,
            "medias_por_regiao": medias_por_regiao
        }
    
    @staticmethod
    def imprimir_estatisticas(stats: Dict[str, any]) -> None:
        print("\n" + "="*50)
        print("ESTATÍSTICAS")
        print("="*50)
        print(f"Total de municípios: {stats['total_municipios']}")
        print(f"Total OK: {stats['total_ok']}")
        print(f"Total não encontrado: {stats['total_nao_encontrado']}")
        print(f"Total erro API: {stats['total_erro_api']}")
        print(f"População total (OK): {stats['pop_total_ok']}")
        print("\nMédias por região:")
        for regiao, media in stats['medias_por_regiao'].items():
            print(f"  {regiao}: {media:.2f}")
        print("="*50 + "\n")

