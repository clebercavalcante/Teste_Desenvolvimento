import os
import requests
from typing import Optional
from dotenv import load_dotenv

load_dotenv()


class AuthService:
    def __init__(self):
        self.auth_url = os.getenv(
            "SUPABASE_AUTH_URL",
            "https://mynxlubykylncinttggu.supabase.co/auth/v1/token?grant_type=password"
        )
        self.api_key = os.getenv(
            "SUPABASE_API_KEY",
            "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Im15bnhsdWJ5a3lsbmNpbnR0Z2d1Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NjUxODg2NzAsImV4cCI6MjA4MDc2NDY3MH0.Z-zqiD6_tjnF2WLU167z7jT5NzZaG72dWH0dpQW1N-Y"
        )
        self.email = os.getenv("SUPABASE_EMAIL", "cleber.cavalcante10@gmail.com")
        self.password = os.getenv("SUPABASE_PASSWORD", "*Cleber123")
    
    def get_access_token(self) -> Optional[str]:
        try:
            headers = {
                "Content-Type": "application/json",
                "apikey": self.api_key
            }
            
            payload = {
                "email": self.email,
                "password": self.password
            }
            
            response = requests.post(
                self.auth_url,
                headers=headers,
                json=payload,
                timeout=30
            )
            
            response.raise_for_status()
            data = response.json()
            
            access_token = data.get("access_token")
            if access_token:
                print(f"✓ Autenticação realizada com sucesso para {self.email}")
                return access_token
            else:
                print("✗ Erro: access_token não encontrado na resposta")
                return None
                
        except requests.exceptions.RequestException as e:
            print(f"✗ Erro ao fazer login: {e}")
            if hasattr(e, 'response') and e.response is not None:
                print(f"  Resposta: {e.response.text}")
            return None
        except Exception as e:
            print(f"✗ Erro inesperado durante autenticação: {e}")
            return None

