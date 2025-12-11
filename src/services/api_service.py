import os
import json
import requests
from typing import Dict, Optional
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()


class APIService:
    def __init__(self):
        self.function_url = os.getenv(
            "SUPABASE_FUNCTION_URL",
            "https://mynxlubykylncinttggu.functions.supabase.co/ibge-submit"
        )
    
    def enviar_estatisticas(
        self, 
        stats: Dict[str, any], 
        access_token: str
    ) -> Optional[Dict[str, any]]:
        try:
            headers = {
                "Authorization": f"Bearer {access_token}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "stats": stats
            }
            
            print(f"\n{'='*50}")
            print("PAYLOAD ENVIADO")
            print(f"{'='*50}")
            print(json.dumps(payload, indent=2, ensure_ascii=False))
            print(f"{'='*50}\n")
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            arquivo_payload = f"payload_estatisticas_{timestamp}.json"
            
            try:
                with open(arquivo_payload, "w", encoding="utf-8") as f:
                    json.dump(payload, f, indent=2, ensure_ascii=False)
                print(f"✓ Payload salvo em {arquivo_payload}")
            except Exception as e:
                print(f"⚠ Aviso: Não foi possível salvar o payload: {e}")
            
            print(f"Enviando estatísticas para {self.function_url}...")
            response = requests.post(
                self.function_url,
                headers=headers,
                json=payload,
                timeout=30
            )
            
            response.raise_for_status()
            resultado = response.json()
            
            print("✓ Estatísticas enviadas com sucesso!")
            print(f"\n{'='*50}")
            print("RESULTADO DA CORREÇÃO")
            print(f"{'='*50}")
            print(f"Email: {resultado.get('email', 'N/A')}")
            print(f"Score: {resultado.get('score', 'N/A')}")
            print(f"Feedback: {resultado.get('feedback', 'N/A')}")
            print(f"{'='*50}\n")
            
            return resultado
            
        except requests.exceptions.RequestException as e:
            print(f"✗ Erro ao enviar estatísticas: {e}")
            if hasattr(e, 'response') and e.response is not None:
                print(f"  Resposta: {e.response.text}")
            return None
        except Exception as e:
            print(f"✗ Erro inesperado ao enviar estatísticas: {e}")
            return None
