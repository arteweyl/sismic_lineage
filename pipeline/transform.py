import json
import pandas as pd

def transform_raw_to_dataframe(json_path: str) -> pd.DataFrame:
    """
    Lê o arquivo GeoJSON brutos do USGS, extrai propriedades e geometrias tridimensionais
    dos terremotos e as converte em um DataFrame limpo do Pandas.
    """
    with open(json_path, "r", encoding="utf-8") as f:
        raw_data = json.load(f)
        
    features = raw_data.get("features", [])
    if not features:
        return pd.DataFrame()
        
    records = []
    for feature in features:
        props = feature.get("properties", {})
        geom = feature.get("geometry", {})
        coords = geom.get("coordinates", [0, 0, 0])
        
        records.append({
            "id": feature.get("id"),
            "mag": props.get("mag"),
            "place": props.get("place"),
            "time": props.get("time"),  # Epoch ms
            "alert": props.get("alert"),
            "status": props.get("status"),
            "tsunami": props.get("tsunami"),
            "sig": props.get("sig"),
            "net": props.get("net"),
            "longitude": coords[0],
            "latitude": coords[1],
            "depth": coords[2] if len(coords) > 2 else 0
        })
        
    df = pd.DataFrame(records)
    
    # Conversão de epoch time para datetime UTC
    df['datetime'] = pd.to_datetime(df['time'], unit='ms')
    df.drop(columns=['time'], inplace=True)
    
    return df
