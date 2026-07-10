import duckdb

def generate_daily_earthquake_metrics(db_path: str, source_table: str, target_table: str) -> tuple:
    """
    Executa agregação analítica no DuckDB a partir da tabela de origem 
    e salva os resultados na tabela de destino. Retorna as métricas calculadas.
    """
    con = duckdb.connect(db_path)
    try:
        query = f"""
        CREATE OR REPLACE TABLE {target_table} AS
        SELECT 
            CURRENT_DATE as analysis_date,
            COUNT(*) as total_earthquakes,
            ROUND(AVG(mag), 2) as avg_magnitude,
            MAX(mag) as max_magnitude,
            SUM(CASE WHEN tsunami = 1 THEN 1 ELSE 0 END) as tsunami_warnings,
            (SELECT place FROM {source_table} ORDER BY mag DESC LIMIT 1) as strongest_earthquake_place
        FROM {source_table}
        """
        con.execute(query)
        # Retorna o registro da linha gerada para validação/logs
        row = con.execute(f"SELECT * FROM {target_table}").fetchone()
        return row
    finally:
        con.close()
