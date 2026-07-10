import pandas as pd
import duckdb

def load_dataframe_to_duckdb(df: pd.DataFrame, db_path: str, table_name: str) -> int:
    """
    Grava o DataFrame do Pandas em uma tabela do DuckDB.
    Substitui a tabela caso ela já exista. Retorna a quantidade de linhas gravadas.
    """
    if df.empty:
        return 0
        
    con = duckdb.connect(db_path)
    try:
        # Utiliza a integração nativa do DuckDB para ler variáveis locais do Pandas (df)
        con.execute(f"CREATE OR REPLACE TABLE {table_name} AS SELECT * FROM df")
        count = con.execute(f"SELECT COUNT(*) FROM {table_name}").fetchone()[0]
        return count
    finally:
        con.close()
