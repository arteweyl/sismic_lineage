# SismicLineage 🌍🛰️

O **SismicLineage** é um projeto hands-on prático para demonstrar a captura e visualização de linhagem de dados (Data Lineage) em tempo real utilizando o padrão **OpenLineage** integrado ao **Marquez** e processamento analítico local com **DuckDB**.

O pipeline consome dados sismológicos reais da API pública da **USGS (U.S. Geological Survey)** sobre terremotos globais nas últimas 24 horas, processa com **Pandas**, carrega as tabelas analíticas em um banco **DuckDB** local e registra programaticamente a linhagem e o histórico de execuções.

---

## 🏗️ Arquitetura do Grafo de Linhagem

O pipeline é composto por 3 tarefas principais (`Jobs`), cada uma registrando seus respectivos datasets de entrada e saída no Marquez:

```mermaid
graph LR
    USGS["API USGS (HTTP)"] -->|extract_usgs_earthquakes| RawJSON["data/raw/earthquakes.json"]
    RawJSON -->|transform_and_load_earthquakes| DuckDB["raw_earthquakes (DuckDB Table)"]
    DuckDB -->|generate_daily_metrics| Metrics["daily_metrics (DuckDB Table)"]

    style USGS fill:#f9f,stroke:#333,stroke-width:2px
    style DuckDB fill:#bbf,stroke:#333,stroke-width:2px
    style Metrics fill:#bbf,stroke:#333,stroke-width:2px
```

---

## 🛠️ Pré-requisitos

Para rodar este projeto localmente, certifique-se de ter instalado:
* **Docker** e **Docker Compose**
* **Python 3.9+**

---

## 🚀 Como Executar o Projeto

### 1. Iniciar o Servidor do Marquez (Metadados & UI)

Navegue até a pasta do projeto e suba os serviços do Marquez utilizando o Docker Compose:

```bash
docker compose up -d
```

Isso iniciará:
* **PostgreSQL** (Banco de metadados do Marquez na porta `5432`)
* **Marquez API** (Backend do OpenLineage escutando na porta `5000`)
* **Marquez Web UI** (Interface gráfica disponível na porta `3000`)

Você pode verificar se está tudo funcionando acessando: [http://localhost:3000](http://localhost:3000).

---

### 2. Configurar o Ambiente Python

Crie um ambiente virtual e instale as dependências necessárias:

```bash
# Criar ambiente virtual
python3 -m venv venv

# Ativar ambiente virtual (Linux/macOS/WSL)
source venv/bin/activate

# Instalar dependências
pip install -r requirements.txt
```

---

### 3. Executar o Pipeline de Ingestão e Emitir Linhagem

Execute o script principal do pipeline:

```bash
python main.py
```

O script fará o seguinte fluxo automático:
1. Conecta-se à API da USGS e baixa os terremotos registrados nas últimas 24 horas, considerando o horário UTC (`minmagnitude >= 2.0`).
2. Grava os dados brutos no arquivo local `data/raw/earthquakes.json` (emite os eventos de `START` e `COMPLETE` de extração).
3. Converte a estrutura de GeoJSON para DataFrame e faz a carga no banco local `data/warehouse/earthquakes.db` na tabela `raw_earthquakes` (emite eventos de transformação).
4. Executa queries analíticas no DuckDB para gerar a tabela `daily_metrics` consolidando o total de terremotos, magnitude média, alertas de tsunami e localização do evento mais forte das últimas 24h (emite eventos de métricas).

---

## 📊 Visualizando a Linhagem no Marquez

1. Abra seu navegador em [http://localhost:3000](http://localhost:3000).
2. Selecione o Namespace **`sismic_lineage`** no canto superior esquerdo da tela.
3. Você verá o grafo de linhagem completo conectando a API da USGS, os arquivos intermediários e as tabelas finais do DuckDB!
4. Clique em qualquer Job ou Dataset para inspecionar suas entradas e saídas, o histórico de Runs (sucessos/falhas) e a duração das execuções.
