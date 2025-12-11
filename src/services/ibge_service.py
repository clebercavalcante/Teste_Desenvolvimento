import os
import requests
from typing import List, Dict, Optional
from dotenv import load_dotenv

load_dotenv()


class IBGEService:
    REGIOES = {
        "1": "Norte",
        "2": "Nordeste",
        "3": "Sudeste",
        "4": "Sul",
        "5": "Centro-Oeste"
    }
    
    def __init__(self):
        self.api_url = os.getenv(
            "IBGE_API_URL",
            "https://servicodados.ibge.gov.br/api/v1/localidades/municipios"
        )
        self._municipios_cache: Optional[List[Dict]] = None
    
    def _fetch_all_municipios(self) -> List[Dict]:
        if self._municipios_cache is not None:
            return self._municipios_cache
        
        try:
            response = requests.get(self.api_url, timeout=60)
            response.raise_for_status()
            municipios = response.json()
            self._municipios_cache = municipios
            print(f"✓ Carregados {len(municipios)} municípios da API do IBGE")
            return municipios
        except requests.exceptions.RequestException as e:
            print(f"✗ Erro ao buscar municípios do IBGE: {e}")
            raise
        except Exception as e:
            print(f"✗ Erro inesperado ao buscar municípios: {e}")
            raise
    
    def _get_regiao_from_municipio(self, municipio: Dict) -> str:
        try:
            uf_data = municipio.get("microrregiao", {}).get("mesorregiao", {}).get("UF", {})
            regiao_data = uf_data.get("regiao", {})
            
            if regiao_data:
                regiao_nome = regiao_data.get("nome", "")
                if regiao_nome:
                    return regiao_nome
                
                regiao_id = regiao_data.get("id", "")
                if regiao_id:
                    return self.REGIOES.get(str(regiao_id), "Desconhecida")
            
            uf_code = uf_data.get("id", "")
            if uf_code:
                return self._get_regiao_from_uf_code(uf_code)
            
            return "Desconhecida"
        except Exception:
            return "Desconhecida"
    
    def _get_regiao_from_uf_code(self, uf_code: str) -> str:
        try:
            uf_url = f"https://servicodados.ibge.gov.br/api/v1/localidades/estados/{uf_code}"
            response = requests.get(uf_url, timeout=10)
            response.raise_for_status()
            uf_data = response.json()
            regiao_data = uf_data.get("regiao", {})
            regiao_nome = regiao_data.get("nome", "")
            if regiao_nome:
                return regiao_nome
            regiao_code = regiao_data.get("id", "")
            return self.REGIOES.get(str(regiao_code), "Desconhecida")
        except Exception:
            return "Desconhecida"
    
    def buscar_municipio(
        self, 
        nome_municipio: str, 
        matching_func,
        populacao_input: Optional[int] = None
    ) -> Dict[str, any]:
        try:
            municipios = self._fetch_all_municipios()
            resultado = matching_func(nome_municipio, municipios, populacao_input)
            
            if resultado["status"] in ["OK", "AMBIGUO"] and resultado["municipio"]:
                municipio = resultado["municipio"]
                uf_sigla = municipio["microrregiao"]["mesorregiao"]["UF"]["sigla"]
                regiao = self._get_regiao_from_municipio(municipio)
                status_final = resultado["status"]
                
                return {
                    "municipio_ibge": municipio["nome"],
                    "uf": uf_sigla,
                    "regiao": regiao,
                    "id_ibge": municipio["id"],
                    "status": status_final
                }
            else:
                return {
                    "municipio_ibge": "",
                    "uf": "",
                    "regiao": "",
                    "id_ibge": "",
                    "status": resultado["status"]
                }
                
        except requests.exceptions.RequestException:
            return {
                "municipio_ibge": "",
                "uf": "",
                "regiao": "",
                "id_ibge": "",
                "status": "ERRO_API"
            }
        except Exception as e:
            print(f"✗ Erro inesperado ao buscar município {nome_municipio}: {e}")
            return {
                "municipio_ibge": "",
                "uf": "",
                "regiao": "",
                "id_ibge": "",
                "status": "ERRO_API"
            }

