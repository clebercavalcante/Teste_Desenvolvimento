from typing import Dict, List, Optional
from unidecode import unidecode

MAPEAMENTO_MANUAL = {}


def levenshtein_distance(s1: str, s2: str) -> int:
    if len(s1) < len(s2):
        return levenshtein_distance(s2, s1)
    
    if len(s2) == 0:
        return len(s1)
    
    previous_row = range(len(s2) + 1)
    for i, c1 in enumerate(s1):
        current_row = [i + 1]
        for j, c2 in enumerate(s2):
            insertions = previous_row[j + 1] + 1
            deletions = current_row[j] + 1
            substitutions = previous_row[j] + (c1 != c2)
            current_row.append(min(insertions, deletions, substitutions))
        previous_row = current_row
    
    return previous_row[-1]


def normalizar_nome(nome: str) -> str:
    if not nome:
        return ""
    return unidecode(nome.lower().strip())


def calcular_similaridade(str1: str, str2: str) -> float:
    if not str1 or not str2:
        return 0.0
    
    str1_norm = normalizar_nome(str1)
    str2_norm = normalizar_nome(str2)
    
    if str1_norm == str2_norm:
        return 1.0
    
    if str1_norm in str2_norm or str2_norm in str1_norm:
        menor = min(len(str1_norm), len(str2_norm))
        maior = max(len(str1_norm), len(str2_norm))
        return menor / maior if maior > 0 else 0.0
    
    distancia = levenshtein_distance(str1_norm, str2_norm)
    maior_len = max(len(str1_norm), len(str2_norm))
    
    if maior_len == 0:
        return 0.0
    
    similaridade = 1.0 - (distancia / maior_len)
    return max(0.0, similaridade)


def buscar_populacao_municipio(id_municipio: str) -> Optional[int]:
    try:
        import requests
        url = f"https://servicodados.ibge.gov.br/api/v3/agregados/6579/periodos/-6/variaveis/9324?localidades=N6[{id_municipio}]"
        response = requests.get(url, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            if data and len(data) > 0:
                for item in data:
                    resultados = item.get("resultados", [])
                    for resultado in resultados:
                        series = resultado.get("series", [])
                        for serie in series:
                            serie_data = serie.get("serie", {})
                            for periodo, valor in serie_data.items():
                                if valor:
                                    try:
                                        return int(valor)
                                    except (ValueError, TypeError):
                                        continue
        
        return None
    except Exception:
        return None


def buscar_municipio(
    nome_input: str, 
    municipios: List[Dict],
    populacao_input: Optional[int] = None
) -> Dict[str, any]:
    nome_normalizado = normalizar_nome(nome_input)
    
    if nome_normalizado in MAPEAMENTO_MANUAL:
        id_esperado = MAPEAMENTO_MANUAL[nome_normalizado]
        for municipio in municipios:
            if int(municipio.get("id", 0)) == id_esperado:
                return {
                    "status": "OK",
                    "municipio": municipio,
                    "matches": []
                }
    
    matches_exatos = []
    for municipio in municipios:
        nome_ibge = municipio.get("nome", "")
        nome_ibge_norm = normalizar_nome(nome_ibge)
        
        if nome_normalizado == nome_ibge_norm:
            matches_exatos.append(municipio)
    
    if matches_exatos:
        if len(matches_exatos) == 1:
            return {
                "status": "OK",
                "municipio": matches_exatos[0],
                "matches": []
            }
        else:
            if populacao_input is not None:
                matches_com_populacao = []
                for municipio in matches_exatos:
                    id_municipio = str(municipio.get("id", ""))
                    populacao = buscar_populacao_municipio(id_municipio)
                    
                    if populacao is not None:
                        diferenca_percentual = abs(populacao - populacao_input) / max(populacao_input, 1)
                        matches_com_populacao.append({
                            "municipio": municipio,
                            "populacao": populacao,
                            "diferenca_percentual": diferenca_percentual
                        })
                
                if matches_com_populacao:
                    matches_com_populacao.sort(key=lambda x: x["diferenca_percentual"])
                    melhor_match = matches_com_populacao[0]
                    
                    if melhor_match["diferenca_percentual"] < 0.3:
                        return {
                            "status": "OK",
                            "municipio": melhor_match["municipio"],
                            "matches": matches_exatos
                        }
            
            if populacao_input is not None and populacao_input > 500000:
                estados_prioritarios = ["SP", "RJ", "MG", "RS", "PR", "BA", "SC"]
                for estado in estados_prioritarios:
                    for municipio in matches_exatos:
                        uf_sigla = municipio.get("microrregiao", {}).get("mesorregiao", {}).get("UF", {}).get("sigla", "")
                        if uf_sigla == estado:
                            return {
                                "status": "OK",
                                "municipio": municipio,
                                "matches": matches_exatos
                            }
            
            matches_exatos_ordenados = sorted(matches_exatos, key=lambda x: int(x.get("id", 0)))
            return {
                "status": "AMBIGUO",
                "municipio": matches_exatos_ordenados[0],
                "matches": matches_exatos
            }
    
    matches_similares = []
    for municipio in municipios:
        nome_ibge = municipio.get("nome", "")
        similaridade = calcular_similaridade(nome_input, nome_ibge)
        
        if similaridade > 0:
            matches_similares.append({
                "municipio": municipio,
                "similaridade": similaridade
            })
    
    matches_similares.sort(key=lambda x: x["similaridade"], reverse=True)
    
    THRESHOLD_SIMILARIDADE = 0.7
    
    if matches_similares and matches_similares[0]["similaridade"] >= THRESHOLD_SIMILARIDADE:
        melhor_match = matches_similares[0]
        
        if populacao_input is not None:
            id_municipio = str(melhor_match["municipio"].get("id", ""))
            populacao_municipio = buscar_populacao_municipio(id_municipio)
            
            if populacao_municipio is not None:
                diferenca_percentual = abs(populacao_municipio - populacao_input) / max(populacao_input, 1)
                
                if diferenca_percentual > 0.5:
                    return {
                        "status": "NAO_ENCONTRADO",
                        "municipio": None,
                        "matches": []
                    }
        
        return {
            "status": "OK",
            "municipio": melhor_match["municipio"],
            "matches": [m["municipio"] for m in matches_similares[:5]] 
        }
    
    return {
        "status": "NAO_ENCONTRADO",
        "municipio": None,
        "matches": []
    }

