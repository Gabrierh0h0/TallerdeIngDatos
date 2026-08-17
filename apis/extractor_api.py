"""
Script de Extracción y Normalización de API-Football (v3.football.api-sports.io)
Asignatura: Ingeniería de Datos - Taller 1 (2026-2)

Extrae información de equipos, partidos y clasificación para la Copa Mundial de Fútbol 2022
(league=1, season=2022) utilizando la librería requests, implementa caching local en disco,
normaliza las respuestas JSON anidadas y guarda los resultados en archivos Parquet.
"""

import os
import json
import logging
from datetime import datetime
from typing import Dict, Any, List

import requests
import pandas as pd
from dotenv import load_dotenv

# Configuración de Logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler()]
)

# Cargar variables de entorno
load_dotenv()
API_SPORTS_KEY = os.getenv("API_SPORTS_KEY", "")
STUDENT_NAME = os.getenv("STUDENT_NAME", "Estudiante_Ingenieria_de_Datos")

BASE_URL = "https://v3.football.api-sports.io"
LEAGUE_ID = 1
SEASON = 2022

CACHE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_raw_cache")


def ensure_cache_dir():
    """Asegura que el directorio de caché exista."""
    os.makedirs(CACHE_DIR, exist_ok=True)


def get_cache_filepath(endpoint: str, params: Dict[str, Any], page: int = 1) -> str:
    """Genera una ruta de archivo única para cachear la respuesta de la API."""
    ensure_cache_dir()
    clean_endpoint = endpoint.strip("/").replace("/", "_")
    param_str = "_".join([f"{k}{v}" for k, v in sorted(params.items())])
    filename = f"{clean_endpoint}_{param_str}_page{page}.json"
    return os.path.join(CACHE_DIR, filename)


def fetch_endpoint_data(endpoint: str, params: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Realiza solicitudes HTTP con requests gestionando:
    - Caching local en _raw_cache/
    - Paginación dinámica
    - Control de errores de API

    Si la API Key no está configurada o la API retorna errores, se lanza una excepción.
    """
    if not API_SPORTS_KEY or API_SPORTS_KEY == "coloque_aqui_su_api_key":
        raise ValueError(
            "No se ha configurado API_SPORTS_KEY válida en .env. "
            "Configure su clave de API-Football antes de ejecutar el extractor."
        )

    results = []
    page = 1
    total_pages = 1

    headers = {
        "x-apisports-key": API_SPORTS_KEY,
        "x-rapidapi-host": "v3.football.api-sports.io"
    }

    while page <= total_pages:
        cache_path = get_cache_filepath(endpoint, params, page)

        # 1. Verificar si existe en caché
        if os.path.exists(cache_path):
            logging.info(f"Cargando respuesta de la API desde caché local: {cache_path}")
            with open(cache_path, "r", encoding="utf-8") as f:
                data = json.load(f)
        else:
            # 2. Hacer solicitud HTTP real a API-Sports
            current_params = params.copy()
            current_params["page"] = page
            url = f"{BASE_URL}{endpoint}"
            logging.info(f"Consultando API remota: {url} | Params: {current_params}")

            response = requests.get(url, headers=headers, params=current_params, timeout=15)
            if response.status_code != 200:
                raise RuntimeError(
                    f"Error HTTP {response.status_code} al consultar {url}: {response.text}"
                )

            data = response.json()

            # Verificar errores internos informados por la API
            api_errors = data.get("errors")
            if api_errors and len(api_errors) > 0:
                raise RuntimeError(
                    f"La API retornó errores para {endpoint}: {api_errors}"
                )

            # Guardar respuesta en caché local
            with open(cache_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)

        # Extraer elementos de la página actual
        items = data.get("response", [])
        if not items and page == 1:
            logging.warning(f"La API no retornó datos para {endpoint} con params {params}.")

        results.extend(items)

        # Paginación
        paging = data.get("paging", {})
        total_pages = paging.get("total", 1)
        page += 1

    return results


def process_teams(raw_teams: List[Dict[str, Any]]) -> pd.DataFrame:
    """Normaliza los datos de equipos a DataFrame plano."""
    extracted_at = datetime.now().isoformat()
    rows = []
    
    for item in raw_teams:
        team = item.get("team", {})
        rows.append({
            "equipo_id": int(team.get("id")) if team.get("id") is not None else None,
            "nombre_equipo": str(team.get("name", "")),
            "codigo_equipo": str(team.get("code", "")) if team.get("code") else None,
            "pais": str(team.get("country", "")),
            "anio_fundacion": int(team.get("founded")) if team.get("founded") is not None else None,
            "es_seleccion_nacional": bool(team.get("national", False)),
            "logo_url": str(team.get("logo", "")),
            "competencia_id": LEAGUE_ID,
            "temporada": SEASON,
            "fecha_extraccion": extracted_at,
            "extraido_por": STUDENT_NAME,
            "endpoint_origen": "/teams"
        })
        
    df = pd.DataFrame(rows)
    df.drop_duplicates(subset=["equipo_id"], inplace=True)
    return df


def process_fixtures(raw_fixtures: List[Dict[str, Any]]) -> pd.DataFrame:
    """Normaliza los datos de partidos (fixtures) a DataFrame plano."""
    extracted_at = datetime.now().isoformat()
    rows = []
    
    for item in raw_fixtures:
        fixture = item.get("fixture", {})
        league = item.get("league", {})
        teams = item.get("teams", {})
        goals = item.get("goals", {})
        score = item.get("score", {})
        penalty = score.get("penalty", {}) if score else {}
        venue = fixture.get("venue", {}) if fixture else {}
        status = fixture.get("status", {}) if fixture else {}

        home_team = teams.get("home", {})
        away_team = teams.get("away", {})
        
        goles_local = goals.get("home") if goals else None
        goles_visitante = goals.get("away") if goals else None

        # Determinar victorias booleanas
        gano_local = bool(home_team.get("winner")) if home_team.get("winner") is not None else False
        gano_visitante = bool(away_team.get("winner")) if away_team.get("winner") is not None else False
        
        rows.append({
            "partido_id": int(fixture.get("id")) if fixture.get("id") is not None else None,
            "competencia_id": int(league.get("id", LEAGUE_ID)),
            "competencia_nombre": str(league.get("name", "World Cup")),
            "temporada": int(league.get("season", SEASON)),
            "ronda": str(league.get("round", "")),
            "fecha_partido": str(fixture.get("date", "")),
            "zona_horaria": str(fixture.get("timezone", "UTC")),
            "estado_partido": str(status.get("long", status.get("short", ""))),
            "minuto_transcurrido": int(status.get("elapsed")) if status.get("elapsed") is not None else None,
            "arbitro": str(fixture.get("referee", "")) if fixture.get("referee") else None,
            "estadio_id": int(venue.get("id")) if venue.get("id") is not None else None,
            "estadio_nombre": str(venue.get("name", "")) if venue.get("name") else None,
            "estadio_ciudad": str(venue.get("city", "")) if venue.get("city") else None,
            "equipo_local_id": int(home_team.get("id")) if home_team.get("id") is not None else None,
            "equipo_local_nombre": str(home_team.get("name", "")),
            "equipo_visitante_id": int(away_team.get("id")) if away_team.get("id") is not None else None,
            "equipo_visitante_nombre": str(away_team.get("name", "")),
            "gano_local": gano_local,
            "gano_visitante": gano_visitante,
            "goles_local": int(goles_local) if goles_local is not None else None,
            "goles_visitante": int(goles_visitante) if goles_visitante is not None else None,
            "penales_local": int(penalty.get("home")) if penalty and penalty.get("home") is not None else None,
            "penales_visitante": int(penalty.get("away")) if penalty and penalty.get("away") is not None else None,
            "fecha_extraccion": extracted_at,
            "extraido_por": STUDENT_NAME,
            "endpoint_origen": "/fixtures"
        })
        
    df = pd.DataFrame(rows)
    df.drop_duplicates(subset=["partido_id"], inplace=True)
    return df


def process_standings(raw_standings: List[Dict[str, Any]]) -> pd.DataFrame:
    """Normaliza los datos de tabla de posiciones (standings) a DataFrame plano."""
    extracted_at = datetime.now().isoformat()
    rows = []
    
    for item in raw_standings:
        league = item.get("league", {})
        standings_list = league.get("standings", [])
        
        # En la API de Football, standings es a menudo una lista de listas (una sublista por grupo)
        for group in standings_list:
            if isinstance(group, dict):
                group = [group]
            for team_entry in group:
                team = team_entry.get("team", {})
                all_stats = team_entry.get("all", {})
                goals_stats = all_stats.get("goals", {})
                
                rows.append({
                    "grupo": str(team_entry.get("group", "")),
                    "posicion": int(team_entry.get("rank")) if team_entry.get("rank") is not None else None,
                    "equipo_id": int(team.get("id")) if team.get("id") is not None else None,
                    "nombre_equipo": str(team.get("name", "")),
                    "puntos": int(team_entry.get("points")) if team_entry.get("points") is not None else None,
                    "partidos_jugados": int(all_stats.get("played")) if all_stats.get("played") is not None else None,
                    "partidos_ganados": int(all_stats.get("win")) if all_stats.get("win") is not None else None,
                    "partidos_empatados": int(all_stats.get("draw")) if all_stats.get("draw") is not None else None,
                    "partidos_perdidos": int(all_stats.get("lose")) if all_stats.get("lose") is not None else None,
                    "goles_favor": int(goals_stats.get("for")) if goals_stats.get("for") is not None else None,
                    "goles_contra": int(goals_stats.get("against")) if goals_stats.get("against") is not None else None,
                    "diferencia_gol": int(team_entry.get("goalsDiff")) if team_entry.get("goalsDiff") is not None else None,
                    "forma_reciente": str(team_entry.get("form", "")),
                    "estado_clasificacion": str(team_entry.get("status", "")),
                    "descripcion_clasificacion": str(team_entry.get("description", "")) if team_entry.get("description") else None,
                    "fecha_actualizacion": str(team_entry.get("update", "")),
                    "competencia_id": int(league.get("id", LEAGUE_ID)),
                    "temporada": int(league.get("season", SEASON)),
                    "fecha_extraccion": extracted_at,
                    "extraido_por": STUDENT_NAME,
                    "endpoint_origen": "/standings"
                })
                
    df = pd.DataFrame(rows)
    df.drop_duplicates(subset=["grupo", "equipo_id"], inplace=True)
    return df


def run_extractor():
    """Ejecuta el pipeline completo de extracción, normalización y guardado en Parquet."""
    output_dir = os.path.dirname(os.path.abspath(__file__))
    os.makedirs(output_dir, exist_ok=True)
    
    params = {"league": LEAGUE_ID, "season": SEASON}
    
    # 1. Consultar endpoints
    logging.info("--- Consultando /teams ---")
    raw_teams = fetch_endpoint_data("/teams", params)
    df_teams = process_teams(raw_teams)
    teams_parquet_path = os.path.join(output_dir, "equipos.parquet")
    df_teams.to_parquet(teams_parquet_path, index=False)
    logging.info(f"Guardado: {teams_parquet_path} ({len(df_teams)} registros)")
    
    logging.info("--- Consultando /fixtures ---")
    raw_fixtures = fetch_endpoint_data("/fixtures", params)
    df_fixtures = process_fixtures(raw_fixtures)
    fixtures_parquet_path = os.path.join(output_dir, "partidos.parquet")
    df_fixtures.to_parquet(fixtures_parquet_path, index=False)
    logging.info(f"Guardado: {fixtures_parquet_path} ({len(df_fixtures)} registros)")
    
    logging.info("--- Consultando /standings ---")
    raw_standings = fetch_endpoint_data("/standings", params)
    df_standings = process_standings(raw_standings)
    standings_parquet_path = os.path.join(output_dir, "clasificacion.parquet")
    df_standings.to_parquet(standings_parquet_path, index=False)
    logging.info(f"Guardado: {standings_parquet_path} ({len(df_standings)} registros)")

    logging.info("Pipeline de API finalizado exitosamente.")


if __name__ == "__main__":
    run_extractor()
