# Projeto de Enriquecimento de Dados de Municípios

Projeto Python para enriquecimento de dados de municípios utilizando a API de localidades do IBGE, com cálculo de estatísticas e envio automático para API de correção.

## 📋 Descrição

Este projeto implementa um sistema completo que:
- Lê dados de municípios e populações de um arquivo CSV
- Enriquece os dados utilizando a API pública do IBGE
- Gera um arquivo CSV com resultados enriquecidos
- Calcula estatísticas dos dados processados
- Envia automaticamente as estatísticas para uma API de correção (Edge Function)

## 🏗️ Estrutura do Projeto

```
.
├── src/
│   ├── __init__.py
│   ├── main.py                 # Arquivo principal que orquestra o fluxo
│   ├── services/
│   │   ├── __init__.py
│   │   ├── auth_service.py     # Serviço de autenticação Supabase
│   │   ├── ibge_service.py     # Integração com API do IBGE
│   │   ├── stats_service.py    # Cálculo de estatísticas
│   │   └── api_service.py      # Envio para API de correção
│   └── utils/
│       ├── __init__.py
│       ├── csv_handler.py      # Leitura/escrita de CSV
│       └── matching.py         # Lógica de matching de municípios
├── input.csv                   # Arquivo de entrada
├── resultado.csv               # Arquivo de saída (gerado)
├── requirements.txt            # Dependências do projeto
├── .env.example              # Exemplo de variáveis de ambiente
├── .gitignore                 # Arquivos ignorados pelo Git
└── README.md                  # Este arquivo
```

## 🚀 Instalação

### Pré-requisitos

- Python 3.8 ou superior
- pip (gerenciador de pacotes Python)

### Passos

1. Clone o repositório ou extraia os arquivos do projeto

2. Crie um ambiente virtual (recomendado):
```bash
python -m venv venv
```

3. Ative o ambiente virtual:
   - Windows:
     ```bash
     venv\Scripts\activate
     ```
   - Linux/Mac:
     ```bash
     source venv/bin/activate
     ```

4. Instale as dependências:
```bash
pip install -r requirements.txt
```

5. Configure as variáveis de ambiente:
   - Copie o arquivo `.env.example` para `.env`
   - Edite o arquivo `.env` com suas credenciais:
     ```
     SUPABASE_EMAIL=seu_email@exemplo.com
     SUPABASE_PASSWORD=sua_senha
     SUPABASE_API_KEY=sua_api_key
     SUPABASE_AUTH_URL=https://mynxlubykylncinttggu.supabase.co/auth/v1/token?grant_type=password
     SUPABASE_FUNCTION_URL=https://mynxlubykylncinttggu.functions.supabase.co/ibge-submit
     IBGE_API_URL=https://servicodados.ibge.gov.br/api/v1/localidades/municipios
     ```

## 📖 Uso

Execute o programa principal:

```bash
python src/main.py
```

O programa irá:
1. Autenticar na API Supabase
2. Ler o arquivo `input.csv`
3. Processar cada município, buscando dados na API do IBGE
4. Gerar o arquivo `resultado.csv`
5. Calcular estatísticas
6. Enviar as estatísticas para a API de correção
7. Exibir o score e feedback recebidos

## 📁 Formato dos Arquivos

### input.csv

Arquivo de entrada com duas colunas:
```csv
municipio,populacao
Niteroi,515317
Sao Paulo,12396372
...
```

### resultado.csv

Arquivo de saída com dados enriquecidos:
```csv
municipio_input,populacao_input,municipio_ibge,uf,regiao,id_ibge,status
Niteroi,515317,Niterói,RJ,Sudeste,3303302,OK
...
```

**Status possíveis:**
- `OK`: Município encontrado e processado com sucesso
- `NAO_ENCONTRADO`: Município não encontrado na API do IBGE
- `ERRO_API`: Erro ao consultar a API do IBGE
- `AMBIGUO`: Múltiplos matches encontrados (usa o melhor match)

## 📊 Estatísticas Calculadas

O programa calcula as seguintes estatísticas:

- `total_municipios`: Total de municípios processados
- `total_ok`: Total de municípios encontrados com sucesso
- `total_nao_encontrado`: Total de municípios não encontrados
- `total_erro_api`: Total de erros na API
- `pop_total_ok`: Soma das populações dos municípios com status OK
- `medias_por_regiao`: Média de população por região (apenas status OK)

## 🔍 Lógica de Matching

O sistema implementa uma lógica robusta de matching que:

1. **Normalização**: Remove acentos, converte para minúsculas e remove espaços extras
2. **Busca exata**: Primeiro tenta encontrar match exato após normalização
3. **Similaridade**: Se não encontrar, calcula similaridade usando algoritmo próprio
4. **Threshold**: Aceita matches com similaridade >= 0.7
5. **Tratamento de ambiguidade**: Identifica casos ambíguos quando há múltiplos matches

### Exemplos de correção automática:

- `Belo Horzionte` → `Belo Horizonte` (correção de erro de digitação)
- `Santo Andre` → `Santo André` (normalização de acentos)
- `Curitba` → `Curitiba` (correção de erro de digitação)
- `Santoo Andre` → `Santo André` (correção de erro de digitação)

## 🛠️ Tecnologias e Bibliotecas

- **Python 3.8+**: Linguagem de programação
- **requests**: Cliente HTTP para chamadas de API
- **python-dotenv**: Gerenciamento de variáveis de ambiente
- **unidecode**: Normalização de caracteres (remoção de acentos)

## 🏛️ Arquitetura

O projeto segue princípios de **Clean Code** e **Separação de Responsabilidades**:

- **Services**: Lógica de negócio e integração com APIs externas
- **Utils**: Funções utilitárias reutilizáveis
- **Main**: Orquestração do fluxo principal

Cada módulo tem uma responsabilidade única e bem definida, facilitando manutenção e testes.

## ⚠️ Tratamento de Erros

O sistema implementa tratamento robusto de erros:

- Erros de autenticação são capturados e reportados
- Falhas na API do IBGE são tratadas e marcadas como `ERRO_API`
- Municípios não encontrados são marcados como `NAO_ENCONTRADO`
- Erros de leitura/escrita de arquivos são reportados claramente
- Timeouts e erros de rede são tratados adequadamente

## 📝 Decisões de Design

### 1. Cache de Municípios
A API do IBGE é consultada uma única vez no início, e os dados são armazenados em memória para melhor performance.

### 2. Matching Tolerante a Erros
Implementação de algoritmo próprio de matching que trata:
- Erros de digitação
- Diferenças de acentuação
- Maiúsculas/minúsculas
- Espaços extras

### 3. Configuração via Variáveis de Ambiente
Credenciais e URLs são configuradas via arquivo `.env` para segurança e flexibilidade.

### 4. Separação de Responsabilidades
Cada serviço tem uma responsabilidade única, facilitando testes e manutenção.

## 🔐 Segurança

- Credenciais não são hardcoded no código
- Uso de variáveis de ambiente para dados sensíveis
- Arquivo `.env` está no `.gitignore`
- Tokens são obtidos dinamicamente via autenticação

## 📄 Licença

Este projeto foi desenvolvido para fins de teste/avaliação.

## 👤 Autor

Desenvolvido seguindo as melhores práticas de programação Python e Clean Code.

