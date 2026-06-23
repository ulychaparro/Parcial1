# Guía de Codificación para Web Scraper (Instrucciones para Claude)

Esta guía define la arquitectura, normas y el orden exacto de implementación para desarrollar el Web Scraper de estadísticas de la UEFA Champions League consumiendo la API de Football-Data.org.

Como asistente de IA (Claude / Antigraviti), utiliza este documento como tu mapa de ruta (roadmap) para generar el código de forma modular y secuencial.

---

## 🦺 Arnés de Contexto Inicial

> **Nota para el desarrollador/usuario:** Proporciona este bloque de contexto al iniciar cualquier sesión de asistencia con IA.

```text
Eres un asistente experto en Python, web scraping y documentación técnica. 
Tu tarea es ayudarme a completar una práctica universitaria de Web Scraping paso a paso.

Contexto del proyecto:
- Sitio: Football-Data.org (API REST pública, gratuita, JSON)
- Liga objetivo: UEFA Champions League (código: CL)
- Datos a extraer: estadísticas de equipos (standings/tabla de posiciones con métricas por equipo)
- Herramientas: Python 3, requests, csv (estándar).
- Entregable final: script modular comentado + archivo .csv + PDF en español con 3 secciones.

Restricciones importantes:
- El código debe ser funcional y modular.
- El CSV debe tener mínimo 20 registros y 12 columnas.
- Todo el PDF debe estar en español.
- El scraper debe respetar el robots.txt y los límites de la API gratuita (10 req/min).
- Cero datos hardcodeados o inventados; todo proviene de la API real.

Cuando yo te diga "siguiente paso", avanza al siguiente bloque del PRD.
Cuando yo te diga "muéstrame el código", genera el código modular completo y comentado.
Cuando yo te diga "genera el CSV de muestra", muestra las primeras filas del CSV esperado.
```

---

## 1. Arquitectura y Estructura de Directorios

El proyecto adopta una estructura jerárquica para mantener la máxima limpieza y organización:

```text
Web Scraper/
│
├── .skills/                 ← Ecosistema de agentes de IA para revisión y auditoría
├── config/                  ← Parámetros y constantes
│   └── settings.py          ← Configuración base cargada desde .env
│
├── src/                     ← Capa de lógica de negocio
│   ├── __init__.py
│   ├── api_client.py        ← Peticiones HTTP y manejo robusto de errores
│   ├── parser.py            ← Procesamiento del JSON y extracción de columnas
│   └── main.py              ← Orquestación, persistencia en CSV y salida en consola
│
├── data/                    ← Archivos generados
│   └── champions_stats.csv  ← Output CSV con encoding utf-8-sig
│
├── docs/                    ← Guías y entregables
│   ├── Claude.md            ← Este roadmap
│   └── Practica_Scraper.pdf ← Reporte final (Ideación, Código, Evidencia)
│
├── requirements.txt         ← requests==2.31.0, python-dotenv==1.0.1
├── .gitignore               ← Exclusión de credenciales y archivos temporales
├── .env.example             ← Plantilla de configuración
└── README.md                ← Documentación general
```

---

## 2. Roadmap de Desarrollo (Orden de Módulos)

Sigue ESTRICTAMENTE este orden en el desarrollo. **No implementes un módulo superior si sus dependencias internas no han sido completadas.**

### Fase 1: Configuración
1. **`config/settings.py`** — Ya implementado. Carga dinámicamente las credenciales y parámetros de competición desde el archivo `.env` utilizando `python-dotenv`.

### Fase 2: Cliente HTTP
2. **`src/api_client.py`** — Implementar la función `obtener_standings()`.
   - **Requisito:** Consumir el endpoint `competitions/CL/standings`. Si la temporada actual devuelve un JSON vacío o sin standings de grupos, probar concatenando el parámetro `?season=2023`.
   - **Manejo de Errores:** Validar `status_code == 200`. Si es `403`, mostrar error de token; si es `429`, advertir límite de velocidad; capturar `ConnectionError` y `Timeout` (10s).

### Fase 3: Procesamiento y Extracción
3. **`src/parser.py`** — Implementar la función `extraer_estadisticas(datos_json)`.
   - **Requisito:** Navegar por la lista `standings`, filtrar únicamente los bloques donde `type == "TOTAL"` para evitar duplicados.
   - **Mapeo de 12 Columnas:** Mapear de cada objeto `table` los campos: `posicion`, `equipo`, `siglas`, `partidos_jugados`, `ganados`, `empatados`, `perdidos`, `puntos`, `goles_favor`, `goles_contra`, `diferencia_goles`, y `grupo`.

### Fase 4: Orquestación y Persistencia
4. **`src/main.py`** — Implementar el flujo de control:
   - Verificar que el token no sea el placeholder inicial.
   - Llamar a `obtener_standings()`.
   - Llamar a `extraer_estadisticas()`.
   - Escribir el archivo CSV en `config.settings.OUTPUT_FILE` utilizando `csv.DictWriter` con `encoding='utf-8-sig'`.
   - Imprimir un resumen en tabla por consola con los 10 primeros equipos.

---

## 3. Normas Inquebrantables de Código (System Prompt Dev Mode)

1. **Tipado Estricto:** Utiliza Type Hints (`dict`, `list`, `Optional`) en todas las firmas de funciones.
2. **Robustez ante Errores:** Nunca falles de manera silenciosa. Usa bloques `try-except` claros y mensajes informativos en consola con prefijos como `[INFO]`, `[OK]`, `[ERROR]`, y `[HINT]`.
3. **Formato Excel-Ready:** El CSV debe ser guardado estrictamente con `encoding="utf-8-sig"` y `newline=""` para asegurar la compatibilidad de tildes en Microsoft Excel.
4. **Calidad de Comentarios:** Proporciona docstrings en formato Google para cada módulo y función, explicando claramente los argumentos y valores de retorno.
5. **Cero Datos Falsos:** Ningún dato estadístico debe ser simulado o hardcodeado. Todo debe emanar directamente de las respuestas de la API.
