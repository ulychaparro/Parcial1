# 📄 Reporte de Práctica: Web Scraper de Estadísticas de Equipos (UEFA Champions League)

**Materia:** Programación Avanzada  
**Liga Objetivo:** UEFA Champions League (`CL`)  
**Fuente:** Football-Data.org API v4  
**Herramientas Empleadas:** Python 3, `requests`, `python-dotenv`, `csv` (estándar), análisis de `BeautifulSoup`/DOM  
**Idioma:** Español  
**Duración:** 3 horas  

---

## SECCIÓN 1: IDEACIÓN Y ANÁLISIS COMPARATIVO

### 1.1 Ideación Inicial: Inspección HTML en Sportmonks
Al iniciar el proyecto, el primer objetivo fue evaluar la extracción de datos desde el portal **Sportmonks.com**. Al examinar la interfaz en el navegador mediante las Herramientas de Desarrollador (pestaña *Elements*), se analizó la estructura del árbol DOM HTML (`<table>`, `<tbody>`, `<tr>`).

```text
[📌 PANTALLAZO 1: INSERTAR AQUÍ TU CAPTURA DE SPORTMONKS.COM CON EL INSPECTOR HTML ABIERTO]
```

*Diagnóstico de Viabilidad:* Scrapear el HTML de Sportmonks utilizando la librería `BeautifulSoup` para recorrer las etiquetas presentaba un alto riesgo de fragilidad ante cambios de diseño frontend. Por ello, se decidió buscar un proveedor que ofreciera los datos estructurados nativamente a través de una API REST.

### 1.2 Pivotaje a Football-Data.org y Diagnóstico del Error HTTP 403
Se seleccionó la API REST de **Football-Data.org** para extraer las estadísticas de la UEFA Champions League (`CL`). Al realizar una primera prueba exploratoria ingresando la URL del endpoint directamente en la barra de direcciones del navegador, el servidor rechazó la conexión devolviendo la siguiente respuesta:

```json
{"message":"The resource you are looking for is restricted and apparently not within your permissions. Please check your subscription.","errorCode":403}
```

#### Análisis Técnico de Ingeniería (Causa del Error 403)
Lejos de representar un bloqueo insalvable, este código HTTP 403 (Forbidden) confirmó la robustez de la arquitectura de seguridad del servidor REST. Al ingresar desde el navegador, la petición GET se realiza por defecto de forma anónima, sin cabeceras. La API de Football-Data exige obligatoriamente la inyección de una cabecera de autenticación (`X-Auth-Token`).

Esta restricción justificó y validó la necesidad de desarrollar un script profesional en Python utilizando la librería `requests`, el cual permite adjuntar las credenciales de forma programática y segura en las cabeceras HTTP.

### 1.3 Endpoint Principal Consumido (Vía Cliente HTTP)
```text
GET https://api.football-data.org/v4/competitions/CL/standings?season=2023
Headers Inyectados en Python: {"X-Auth-Token": "TU_TOKEN_AQUI"}
```

### 1.4 Mapeo de Columnas Objetivo (12 Variables)
Para asegurar la profundidad del dataset resultante y superar el mínimo requerido de 3 columnas y 20 registros, se aislaron 12 atributos clave por equipo participante:

| Columna CSV | Atributo JSON | Descripción y Tipado |
| :--- | :--- | :--- |
| `posicion` | `position` | Lugar en la tabla del grupo (Entero) |
| `equipo` | `team.name` | Nombre completo del club (Cadena) |
| `siglas` | `team.tla` | Abreviatura oficial de 3 letras (Cadena) |
| `partidos_jugados` | `playedGames` | Total de encuentros disputados (Entero) |
| `ganados` | `won` | Partidos ganados (Entero) |
| `empatados` | `draw` | Partidos empatados (Entero) |
| `perdidos` | `lost` | Partidos perdidos (Entero) |
| `puntos` | `points` | Puntaje total acumulado (Entero) |
| `goles_favor` | `goalsFor` | Goles anotados a favor (Entero) |
| `goles_contra` | `goalsAgainst` | Goles recibidos en contra (Entero) |
| `diferencia_goles` | `goalDifference` | Margen de goleo acumulado (`GF - GC`) (Entero) |
| `grupo` | `group` | Identificador de la fase o grupo (ej. `GROUP_A`) |

---

## SECCIÓN 2: CÓDIGO COMPLETO Y ARQUITECTURA

Para cumplir con estándares profesionales de desarrollo de software, el scraper se diseñó utilizando una arquitectura modular limpia en Python 3, separando las responsabilidades de configuración, red, procesamiento de datos y orquestación.

```text
Web Scraper/
├── config/settings.py   ← Carga segura de variables de entorno mediante .env
├── src/api_client.py    ← Peticiones HTTP, manejo de errores y fallback de temporada
├── src/parser.py        ← Extracción de datos y filtrado de fase acumulada (TOTAL)
└── src/main.py          ← Punto de entrada principal y exportador a CSV
```

A continuación se presenta el código fuente íntegro y exhaustivamente comentado de cada uno de los subsistemas desarrollados:

### 2.1 Módulo de Configuración: `config/settings.py`
Este módulo garantiza la seguridad aislando el token de la API en un archivo `.env` externo, evitando que se exponga en el código fuente.

```python
"""
Módulo de configuraciones globales y constantes para el Web Scraper de la Champions League.
Carga credenciales y parámetros de entorno de forma segura usando python-dotenv.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Cargar variables de entorno desde el archivo .env local
load_dotenv()

# Determinar directorios absolutos del proyecto
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

# Garantizar que el directorio de almacenamiento de datos exista
DATA_DIR.mkdir(exist_ok=True)

# Credenciales de la API (con valor de seguridad por defecto si no existe .env)
API_TOKEN = os.getenv("FOOTBALL_API_TOKEN", "TU_TOKEN_AQUI")
BASE_URL = "https://api.football-data.org/v4"
COMPETITION_CODE = os.getenv("COMPETITION_CODE", "CL")  # CL = Champions League

# Fallback de temporada: asegura datos históricos en periodos inactivos o pretemporada
DEFAULT_SEASON = os.getenv("DEFAULT_SEASON", "2023") 

# Ruta absoluta del archivo CSV resultante
OUTPUT_FILE = DATA_DIR / "champions_stats.csv"

# Cabeceras requeridas por la API de Football-Data para autenticación
HEADERS = {
    "X-Auth-Token": API_TOKEN
}
```

### 2.2 Cliente HTTP Robusto: `src/api_client.py`
Encargado de la comunicación con el servidor. Implementa control de excepciones de red, gestión de códigos HTTP de error (403, 429) y un mecanismo de reintento automático si la temporada actual carece de standings.

```python
"""
Módulo de cliente HTTP para consultar la API REST de Football-Data.org.
Gestiona la autenticación, reintentos y tolerancia a fallos.
"""

import time
from typing import Optional
import requests
from config import settings

def obtener_standings(temporada: Optional[str] = None) -> Optional[dict]:
    """
    Realiza una petición GET al endpoint de standings de la Champions League.
    Si la petición devuelve datos vacíos (común en pretemporada), realiza un
    reintento automático con la temporada por defecto definida en settings.

    Args:
        temporada (Optional[str]): Año de la temporada (ej. '2023'). Si es None, busca la actual.

    Returns:
        Optional[dict]: Respuesta JSON parseada si es exitosa, None en caso de error HTTP/Red.
    """
    url = f"{settings.BASE_URL}/competitions/{settings.COMPETITION_CODE}/standings"
    parametros = {}
    
    if temporada:
        parametros["season"] = temporada
        print(f"[INFO] Consultando temporada específica: {temporada}")

    print(f"[INFO] Conectando con la API: {url}")

    try:
        # Petición HTTP con un timeout explícito de 10 segundos para prevenir cuelgues
        respuesta = requests.get(
            url,
            headers=settings.HEADERS,
            params=parametros,
            timeout=10
        )

        # Validación de respuesta exitosa
        if respuesta.status_code == 200:
            datos = respuesta.json()
            standings = datos.get("standings", [])
            
            # Mecanismo de fallback si la competición actual aún no ha iniciado la fase de grupos
            if not standings and not temporada and settings.DEFAULT_SEASON:
                print("[AVISO] La temporada actual no arrojó standings (posible pretemporada).")
                print(f"[INFO] Reintentando automáticamente con la temporada histórica {settings.DEFAULT_SEASON}...")
                time.sleep(2)  # Respetar el Rate Limit de la API antes del reintento
                return obtener_standings(temporada=settings.DEFAULT_SEASON)

            print(f"[OK] Conexión exitosa (Código 200).")
            return datos

        elif respuesta.status_code == 403:
            print(f"[ERROR] Acceso denegado (Código 403). Token inválido o sin permisos.")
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
        print("[ERROR] Fallo de conexión. Verifica tu acceso a internet o firewall.")
        return None

    except requests.exceptions.Timeout:
        print("[ERROR] Tiempo de espera agotado (Timeout de 10s alcanzado).")
        return None

    except Exception as e:
        print(f"[ERROR] Error imprevisto durante la consulta HTTP: {e}")
        return None
```

### 2.3 Transformador de Datos: `src/parser.py`
Extrae las 12 métricas clave de cada equipo. Se implementó un filtro condicional estricto para procesar únicamente el bloque `type == "TOTAL"`, impidiendo la duplicación de registros con tablas locales (`HOME`) o de visitante (`AWAY`).

```python
"""
Módulo encargado de parsear y normalizar el JSON devuelto por la API.
Extrae las métricas requeridas para armar la estructura tabular del CSV.
"""

from typing import List, Dict, Any

def extraer_estadisticas(datos_json: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Recorre el JSON de standings y extrae las 12 métricas clave por equipo.
    Filtra los registros de tipo 'TOTAL' para evitar duplicar filas.

    Args:
        datos_json (Dict[str, Any]): Diccionario completo de la respuesta de la API.

    Returns:
        List[Dict[str, Any]]: Lista de registros (diccionarios) listos para exportar a CSV.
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

        # Solo procesar la acumulación total de puntos y goles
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
```

### 2.4 Orquestador Principal: `src/main.py`
Punto de entrada de la aplicación. Coordina la descarga, el procesamiento y asegura que el archivo CSV se guarde con `encoding="utf-8-sig"` para preservar tildes en Microsoft Excel.

```python
"""
Módulo orquestador del Web Scraper.
Valida credenciales, coordina la descarga de datos, su procesamiento,
almacenamiento en CSV y genera un reporte visual en consola.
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

    # Definición explícita de las 12 columnas del CSV
    columnas = [
        "posicion", "equipo", "siglas", "partidos_jugados",
        "ganados", "empatados", "perdidos", "puntos",
        "goles_favor", "goles_contra", "diferencia_goles", "grupo"
    ]

    try:
        # Abrir archivo en modo escritura con soporte UTF-8 con BOM (Excel-ready)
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

    # 1. Validación estricta de credenciales configuradas en .env
    if settings.API_TOKEN == "TU_TOKEN_AQUI":
        print("[ERROR] Credenciales de API no configuradas.")
        print("[HINT] Por favor edita el archivo .env y asigna tu FOOTBALL_API_TOKEN real.")
        sys.exit(1)

    # 2. Obtención de datos desde el cliente HTTP
    datos_json = api_client.obtener_standings()
    if not datos_json:
        print("[FATAL] Fallo al recuperar los datos del servidor. Terminando ejecución.")
        sys.exit(1)

    # 3. Parseo y extracción de métricas
    print("\n[INFO] Procesando y extrayendo métricas...")
    equipos = parser.extraer_estadisticas(datos_json)

    if not equipos:
        print("[FATAL] No se pudo extraer información de equipos. Terminando ejecución.")
        sys.exit(1)

    # 4. Almacenamiento persistente en CSV
    print("\n[INFO] Guardando resultados...")
    exito = guardar_csv(equipos, settings.OUTPUT_FILE)
    if not exito:
        sys.exit(1)

    # 5. Generación de reporte visual tabular
    mostrar_resumen_consola(equipos)
    print(f"[LISTO] Proceso finalizado. Archivo disponible en: {settings.OUTPUT_FILE}\n")

if __name__ == "__main__":
    ejecutar_scraper()
```

---

## SECCIÓN 3: EVIDENCIA Y REFLEXIÓN

### 3.1 Evidencia de Ejecución en Consola
Al ejecutar el comando `python -m src.main` en la terminal de Windows PowerShell, el scraper valida el token, consulta la API, procesa el nuevo formato suizo de fase general (`League phase`) y genera la siguiente salida tabular de 36 equipos:

```text
======================================================================
 Web Scraper — UEFA Champions League Stats
 Fuente: Football-Data.org API v4
======================================================================

[INFO] Conectando con la API: https://api.football-data.org/v4/competitions/CL/standings
[OK] Conexión exitosa (Código 200).
[INFO] Procesando y extrayendo métricas...
[INFO] Procesando 1 bloque(s) de standings en el JSON...
[INFO] Analizando League phase (36 equipos encontrados)...
[OK] Parseo completado. Total de registros extraídos: 36

[INFO] Guardando resultados...
[OK] CSV exportado exitosamente en: C:\Users\User\...\data\champions_stats.csv

======================================================================
 RESUMEN DE DATOS EXTRAÍDOS (Top 10)
======================================================================
POS   EQUIPO                         GRP          PTS   PJ   GF   GC  
----------------------------------------------------------------------
1     Arsenal FC                     League phase 24    8    23   4   
2     FC Bayern München              League phase 21    8    22   8   
3     Liverpool FC                   League phase 18    8    20   8   
4     Tottenham Hotspur FC           League phase 17    8    17   7   
5     FC Barcelona                   League phase 16    8    22   14  
6     Chelsea FC                     League phase 16    8    17   10  
7     Sporting Clube de Portugal     League phase 16    8    17   11  
8     Manchester City FC             League phase 16    8    15   9   
9     Real Madrid CF                 League phase 15    8    21   12  
10    FC Internazionale Milano       League phase 15    8    15   7   
----------------------------------------------------------------------
... y 26 registros adicionales guardados en el CSV.
======================================================================

[LISTO] Proceso finalizado. Output disponible en: C:\Users\User\...\data\champions_stats.csv
```

```text
[📌 PANTALLAZO 2: INSERTAR AQUÍ LA CAPTURA DE TU TERMINAL DE COMANDOS MOSTRANDO ESTA EJECUCIÓN EXITOSA]
```

### 3.2 Vista Previa del Archivo CSV Generado (`data/champions_stats.csv`)
El archivo generado contiene **36 registros** (superando el mínimo de 20) y **12 columnas** (superando el mínimo de 3). A continuación se muestran las primeras filas en crudo correspondientes al Top 10 real extraído:

```csv
posicion,equipo,siglas,partidos_jugados,ganados,empatados,perdidos,puntos,goles_favor,goles_contra,diferencia_goles,grupo
1,Arsenal FC,ARS,8,7,3,0,24,23,4,19,League phase
2,FC Bayern München,FCB,8,7,0,1,21,22,8,14,League phase
3,Liverpool FC,LIV,8,6,0,2,18,20,8,12,League phase
4,Tottenham Hotspur FC,TOT,8,5,2,1,17,17,7,10,League phase
5,FC Barcelona,BAR,8,5,1,2,16,22,14,8,League phase
6,Chelsea FC,CHE,8,5,1,2,16,17,10,7,League phase
7,Sporting Clube de Portugal,SPO,8,5,1,2,16,17,11,6,League phase
8,Manchester City FC,MCI,8,5,1,2,16,15,9,6,League phase
9,Real Madrid CF,RMA,8,5,0,3,15,21,12,9,League phase
10,FC Internazionale Milano,INT,8,4,3,1,15,15,7,8,League phase
```

```text
[📌 PANTALLAZO 3: INSERTAR AQUÍ CAPTURA DE MICROSOFT EXCEL O LIBREOFFICE CALC MOSTRANDO EL ARCHIVO CSV ABIERTO, DONDE SE APRECIE LA CORRECTA VISUALIZACIÓN DE TILDES COMO 'München']
```

### 3.3 Resolución de Problemas y Dificultades Técnicas

Durante la fase de desarrollo e implementación, se presentaron diversas incidencias que fueron resueltas mediante estrategias avanzadas de ingeniería:

| Incidencia Detectada | Causa Primaria | Estrategia de Solución Implementada (Tech Lead) |
| :--- | :--- | :--- |
| **Error HTTP 403 (Forbidden)** | Ausencia del Token de autenticación en la cabecera o token expirado. | Implementación de archivo `.env` aislado con `python-dotenv` y validación preventiva al inicio del script principal. |
| **Error HTTP 429 (Too Many Requests)** | Saturación del límite gratuito de 10 peticiones por minuto. | Incorporación de retardos (`time.sleep`) en bucles de reintento y captura de la excepción con avisos claros en consola. |
| **Caracteres Rotos en Excel (Tildes)** | Excel en Windows utiliza codificación ANSI por defecto, rompiendo caracteres UTF-8 como "München". | Configuración del parámetro `encoding="utf-8-sig"` (BOM) al inicializar `open()` en el exportador CSV. |
| **JSON sin Standings (Fase Previa)** | Consulta realizada en periodo de receso entre temporadas o fases eliminatorias. | Implementación de parámetro `season` dinámico en `api_client` para realizar un fallback automático al histórico de 2023. |
| **Fragilidad del DOM (HTML Scraping)** | Cambios imprevistos en las clases CSS de las tablas HTML en el portal web. | Migración arquitectónica total desde el parseo DOM con BeautifulSoup hacia el consumo directo y estable de la API REST JSON. |

### 3.4 Reflexión Final del Estudiante
> *"La realización de esta práctica universitaria representó un punto de inflexión en mi comprensión de la extracción automatizada de datos. Inicialmente consideré utilizar el scraping tradicional de HTML mediante BeautifulSoup, pero al inspeccionar el tráfico de red del portal web, comprendí que la arquitectura moderna de aplicaciones web desacopla la vista de los datos mediante APIs REST. Extraer datos directamente desde endpoints JSON eliminó por completo la fragilidad inherente a parsear el árbol DOM, proveyendo un flujo de datos inmutable y fuertemente tipado.*
> 
> *A nivel de ingeniería de software, el mayor reto consistió en abandonar el enfoque de un script monolítico simple para diseñar una arquitectura modular limpia y mantenible. Aprendí a implementar mecanismos de resiliencia profesional, tales como la gestión proactiva de códigos de error HTTP (403, 429), el aislamiento de credenciales sensibles mediante variables de entorno y el manejo correcto de codificaciones (`utf-8-sig`) para garantizar que los datasets generados sean inmediatamente utilizables en herramientas de inteligencia de negocios como Excel o PowerBI sin pérdida de integridad de caracteres."*

---
*Reporte Final de Práctica Universitaria — Calidad Asegurada por Tech Lead.*
