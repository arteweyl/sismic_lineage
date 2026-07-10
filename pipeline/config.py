import os

# Caminhos absolutos do projeto
PIPELINE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(PIPELINE_DIR)

RAW_DIR = os.path.join(PROJECT_DIR, "data", "raw")
WAREHOUSE_DIR = os.path.join(PROJECT_DIR, "data", "warehouse")

# Assegura a criação das pastas locais
os.makedirs(RAW_DIR, exist_ok=True)
os.makedirs(WAREHOUSE_DIR, exist_ok=True)

RAW_JSON_PATH = os.path.join(RAW_DIR, "earthquakes.json")
DB_PATH = os.path.join(WAREHOUSE_DIR, "earthquakes.db")

# Configurações globais do OpenLineage
os.environ.setdefault("OPENLINEAGE_URL", "http://localhost:5000")
os.environ.setdefault("OPENLINEAGE_NAMESPACE", "sismic_lineage")

NAMESPACE = os.environ["OPENLINEAGE_NAMESPACE"]
OPENLINEAGE_URL = os.environ["OPENLINEAGE_URL"]
