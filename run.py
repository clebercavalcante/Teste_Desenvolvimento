import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from src.main import processar_municipios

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

