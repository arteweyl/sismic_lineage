import requests
import json

def extract_earthquakes(starttime: str, output_path: str) -> dict:
    """
    Busca dados sismológicos de terremotos da API da USGS a partir de uma data de início.
    Salva o resultado em formato JSON no caminho especificado e retorna o conteúdo.
    """
    url = f"https://earthquake.usgs.gov/fdsnws/event/1/query?format=geojson&starttime={starttime}&minmagnitude=2.0"
    
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    data = response.json()
    
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        
    return data
