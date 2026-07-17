import os
import sys
import uuid
from datetime import datetime, timedelta, timezone
from openlineage.client.run import RunState, Dataset

from pipeline.config import PROJECT_DIR, RAW_JSON_PATH, DB_PATH
from pipeline.lineage import emit_event
from pipeline import (
    extract_earthquakes,
    transform_raw_to_dataframe,
    load_dataframe_to_duckdb,
    generate_daily_earthquake_metrics
)

def run_etl_pipeline():
    print("==========================================================")
    print("🌍 Iniciando Pipeline Sismológica SismicLineage (Modular)")
    print("==========================================================")

    # --- ETAPA 1: Extração ---
    step1_job = "extract_usgs_earthquakes"
    step1_run_id = str(uuid.uuid4())
    start_time = (
        datetime.now(timezone.utc) - timedelta(days=1)
    ).isoformat(timespec="seconds").replace("+00:00", "Z")
    
    inputs_1 = [Dataset(namespace="https://earthquake.usgs.gov", name="/fdsnws/event/1/query")]
    outputs_1 = [Dataset(namespace=f"file://{PROJECT_DIR}", name="data/raw/earthquakes.json")]
    
    print("\n[Etapa 1] Baixando dados brutos da USGS...")
    emit_event(RunState.START, step1_run_id, step1_job, inputs_1, outputs_1)
    try:
        extract_earthquakes(start_time, RAW_JSON_PATH)
        emit_event(RunState.COMPLETE, step1_run_id, step1_job, inputs_1, outputs_1)
    except Exception as e:
        print(f"   ❌ Falha na Etapa 1: {e}")
        emit_event(RunState.FAIL, step1_run_id, step1_job)
        sys.exit(1)

    # --- ETAPA 2: Transformação e Carga ---
    step2_job = "transform_and_load_earthquakes"
    step2_run_id = str(uuid.uuid4())
    
    inputs_2 = [Dataset(namespace=f"file://{PROJECT_DIR}", name="data/raw/earthquakes.json")]
    outputs_2 = [Dataset(namespace=f"duckdb://{DB_PATH}", name="raw_earthquakes")]
    
    print("\n[Etapa 2] Limpando e carregando dados no DuckDB...")
    emit_event(RunState.START, step2_run_id, step2_job, inputs_2, outputs_2)
    try:
        df = transform_raw_to_dataframe(RAW_JSON_PATH)
        row_count = load_dataframe_to_duckdb(df, DB_PATH, "raw_earthquakes")
        print(f"   Sucesso: {row_count} registros carregados na tabela 'raw_earthquakes'.")
        emit_event(RunState.COMPLETE, step2_run_id, step2_job, inputs_2, outputs_2)
    except Exception as e:
        print(f"   ❌ Falha na Etapa 2: {e}")
        emit_event(RunState.FAIL, step2_run_id, step2_job)
        sys.exit(1)

    # --- ETAPA 3: Métricas Analíticas ---
    step3_job = "generate_daily_metrics"
    step3_run_id = str(uuid.uuid4())
    
    inputs_3 = [Dataset(namespace=f"duckdb://{DB_PATH}", name="raw_earthquakes")]
    outputs_3 = [Dataset(namespace=f"duckdb://{DB_PATH}", name="daily_metrics")]
    
    print("\n[Etapa 3] Consolidando estatísticas analíticas...")
    emit_event(RunState.START, step3_run_id, step3_job, inputs_3, outputs_3)
    try:
        metrics = generate_daily_earthquake_metrics(DB_PATH, "raw_earthquakes", "daily_metrics")
        print(f"   Sucesso: Métricas diárias consolidadas.")
        print(f"      -> Total Terremotos: {metrics[1]}")
        print(f"      -> Mag Média: {metrics[2]}")
        print(f"      -> Mag Máxima: {metrics[3]} ({metrics[5]})")
        emit_event(RunState.COMPLETE, step3_run_id, step3_job, inputs_3, outputs_3)
    except Exception as e:
        print(f"   ❌ Falha na Etapa 3: {e}")
        emit_event(RunState.FAIL, step3_run_id, step3_job)
        sys.exit(1)

    print("\n🏆 Pipeline concluído com sucesso!")
    print("💡 Acesse a UI do Marquez em http://localhost:3000")

if __name__ == "__main__":
    run_etl_pipeline()
