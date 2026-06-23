"""
Módulo de cliente HTTP para consultar la API de Football-Data.org.
Gestiona la autenticación, reintentos y manejo robusto de excepciones.
"""

import time
from typing import Optional
import requests
from config import settings


def obtener_standings(temporada: Optional[str] = None) -> Optional[dict]:
    """
    Realiza una petición GET al endpoint de standings de la Champions League.
    Si la petición devuelve datos vacíos (común en pretemporada o fases tempranas),
    realiza un reintento automático con la temporada por defecto definida en settings.

    Args:
        temporada (Optional[str]): Año de la temporada (ej. '2023'). Si es None, busca la actual.

    Returns:
        Optional[dict]: Respuesta JSON parseada si es exitosa, None en caso de error.
    """
    url = f"{settings.BASE_URL}/competitions/{settings.COMPETITION_CODE}/standings"
    parametros = {}
    
    if temporada:
        parametros["season"] = temporada
        print(f"[INFO] Consultando temporada específica: {temporada}")

    print(f"[INFO] Conectando con la API: {url}")

    try:
        respuesta = requests.get(
            url,
            headers=settings.HEADERS,
            params=parametros,
            timeout=10
        )

        if respuesta.status_code == 200:
            datos = respuesta.json()
            # Validar si la respuesta contiene standings efectivos
            standings = datos.get("standings", [])
            
            if not standings and not temporada and settings.DEFAULT_SEASON:
                print("[AVISO] La temporada en curso no arrojó standings (posible pretemporada).")
                print(f"[INFO] Reintentando automáticamente con la temporada {settings.DEFAULT_SEASON}...")
                time.sleep(2)  # Respetar rate limit de la API
                return obtener_standings(temporada=settings.DEFAULT_SEASON)

            print(f"[OK] Conexión exitosa (Código 200).")
            return datos

        elif respuesta.status_code == 403:
            print(f"[ERROR] Acceso denegado (Código 403). El Token es inválido o carece de permisos.")
            print("[HINT] Verifica que tu FOOTBALL_API_TOKEN en el archivo .env sea correcto.")
            return None

        elif respuesta.status_code == 429:
            print(f"[ERROR] Límite de peticiones alcanzado (Código 429).")
            print("[HINT] El plan gratuito permite 10 peticiones/minuto. Espera 60 segundos.")
            return None

        else:
            print(f"[ERROR] Respuesta inesperada del servidor (Código {respuesta.status_code}).")
            print(f"[DETALLE] {respuesta.text}")
            return None

    except requests.exceptions.ConnectionError:
        print("[ERROR] Fallo de conexión. Verifica tu acceso a internet.")
        return None

    except requests.exceptions.Timeout:
        print("[ERROR] Tiempo de espera agotado (Timeout de 10s alcanzado).")
        return None

    except Exception as e:
        print(f"[ERROR] Error imprevisto durante la consulta HTTP: {e}")
        return None
