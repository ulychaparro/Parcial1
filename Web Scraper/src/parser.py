"""
Módulo encargado de parsear y normalizar el JSON devuelto por la API.
Extrae las métricas requeridas para armar la estructura tabular del CSV.
"""

from typing import List, Dict, Any


def extraer_estadisticas(datos_json: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Recorre el JSON de standings y extrae las 12 métricas clave por equipo.
    Filtra estrictamente los registros de tipo 'TOTAL' para evitar duplicar
    filas con estadísticas locales ('HOME') o de visitante ('AWAY').

    Args:
        datos_json (Dict[str, Any]): Diccionario completo de la respuesta de la API.

    Returns:
        List[Dict[str, Any]]: Lista de registros (diccionarios) listos para el CSV.
    """
    equipos: List[Dict[str, Any]] = []
    standings: List[Dict[str, Any]] = datos_json.get("standings", [])

    if not standings:
        print("[AVISO] El JSON de respuesta no contiene bloques de standings.")
        return equipos

    print(f"[INFO] Procesando {len(standings)} bloque(s) de standings en el JSON...")

    for bloque in standings:
        tipo = bloque.get("type", "TOTAL")
        grupo = bloque.get("group", "N/A")
        tabla = bloque.get("table", [])

        # Solo nos interesan las tablas con la acumulación total
        if tipo != "TOTAL":
            continue

        print(f"[INFO] Analizando {grupo} ({len(tabla)} equipos encontrados)...")

        for fila in tabla:
            team_info = fila.get("team", {})
            equipo_data = {
                "posicion": fila.get("position", ""),
                "equipo": team_info.get("name", ""),
                "siglas": team_info.get("tla", ""),
                "partidos_jugados": fila.get("playedGames", 0),
                "ganados": fila.get("won", 0),
                "empatados": fila.get("draw", 0),
                "perdidos": fila.get("lost", 0),
                "puntos": fila.get("points", 0),
                "goles_favor": fila.get("goalsFor", 0),
                "goles_contra": fila.get("goalsAgainst", 0),
                "diferencia_goles": fila.get("goalDifference", 0),
                "grupo": grupo if grupo != "N/A" else "Fase General"
            }
            equipos.append(equipo_data)

    print(f"[OK] Parseo completado. Total de registros extraídos: {len(equipos)}")
    return equipos
