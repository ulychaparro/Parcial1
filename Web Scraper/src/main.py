"""
Módulo orquestador del Web Scraper.
Valida credenciales, coordina la descarga de datos, su procesamiento,
almacenamiento en CSV y genera el reporte visual en consola.
"""

import csv
import sys
from typing import List, Dict, Any
from config import settings
from src import api_client, parser


def guardar_csv(equipos: List[Dict[str, Any]], ruta_salida: Any) -> bool:
    """
    Exporta la lista de estadísticas de equipos a un archivo CSV.
    Utiliza utf-8-sig para la compatibilidad de tildes en Excel.

    Args:
        equipos (List[Dict[str, Any]]): Datos normalizados de los equipos.
        ruta_salida (Path): Ruta del archivo de destino.

    Returns:
        bool: True si la operación fue exitosa, False en caso contrario.
    """
    if not equipos:
        print("[AVISO] No se proporcionaron datos para exportar a CSV.")
        return False

    columnas = [
        "posicion", "equipo", "siglas", "partidos_jugados",
        "ganados", "empatados", "perdidos", "puntos",
        "goles_favor", "goles_contra", "diferencia_goles", "grupo"
    ]

    try:
        with open(ruta_salida, "w", newline="", encoding="utf-8-sig") as archivo:
            escritor = csv.DictWriter(archivo, fieldnames=columnas)
            escritor.writeheader()
            escritor.writerows(equipos)

        print(f"[OK] CSV exportado exitosamente en: {ruta_salida}")
        return True

    except IOError as e:
        print(f"[ERROR] Ocurrió un error al intentar escribir el archivo CSV: {e}")
        return False


def mostrar_resumen_consola(equipos: List[Dict[str, Any]]) -> None:
    """
    Imprime un resumen tabular elegante en consola con los primeros 10 registros.

    Args:
        equipos (List[Dict[str, Any]]): Datos de los equipos.
    """
    print("\n" + "=" * 70)
    print(" RESUMEN DE DATOS EXTRAÍDOS (Top 10)")
    print("=" * 70)
    print(f"{'POS':<5} {'EQUIPO':<30} {'GRP':<12} {'PTS':<5} {'PJ':<4} {'GF':<4} {'GC':<4}")
    print("-" * 70)

    for eq in equipos[:10]:
        print(
            f"{str(eq['posicion']):<5} "
            f"{str(eq['equipo']):<30} "
            f"{str(eq['grupo']):<12} "
            f"{str(eq['puntos']):<5} "
            f"{str(eq['partidos_jugados']):<4} "
            f"{str(eq['goles_favor']):<4} "
            f"{str(eq['goles_contra']):<4}"
        )

    if len(equipos) > 10:
        print("-" * 70)
        print(f"... y {len(equipos) - 10} registros adicionales guardados en el CSV.")
    print("=" * 70 + "\n")


def ejecutar_scraper() -> None:
    """
    Flujo principal de ejecución del Web Scraper.
    """
    print("\n" + "=" * 70)
    print(" Web Scraper — UEFA Champions League Stats")
    print(" Fuente: Football-Data.org API v4")
    print("=" * 70 + "\n")

    # 1. Validar Token
    if settings.API_TOKEN == "TU_TOKEN_AQUI":
        print("[ERROR] Credenciales no configuradas.")
        print("[HINT] Por favor edita el archivo .env y asigna tu FOOTBALL_API_TOKEN real.")
        print("[HINT] Si no tienes cuenta, regístrate en https://www.football-data.org/client/register")
        sys.exit(1)

    # 2. Consultar API
    datos_json = api_client.obtener_standings()
    if not datos_json:
        print("[FATAL] Fallo al recuperar los datos del servidor. Terminando ejecución.")
        sys.exit(1)

    # 3. Parsear JSON
    print("\n[INFO] Procesando y extrayendo métricas...")
    equipos = parser.extraer_estadisticas(datos_json)

    if not equipos:
        print("[FATAL] No se pudo extraer información de equipos. Terminando ejecución.")
        sys.exit(1)

    # 4. Exportar a CSV
    print("\n[INFO] Guardando resultados...")
    exito = guardar_csv(equipos, settings.OUTPUT_FILE)
    if not exito:
        sys.exit(1)

    # 5. Generar Reporte Visual
    mostrar_resumen_consola(equipos)
    print(f"[LISTO] Proceso finalizado. Output disponible en: {settings.OUTPUT_FILE}\n")


if __name__ == "__main__":
    ejecutar_scraper()
