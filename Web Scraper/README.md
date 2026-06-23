# 📋 Web Scraper — Estadísticas de Equipos (UEFA Champions League)

Proyecto de extracción automatizada de estadísticas de fútbol consumiendo la API pública de **Football-Data.org**.

---

## 🎯 Objetivo
Construir un scraper robusto en Python para extraer la tabla de posiciones y estadísticas clave de los equipos de la UEFA Champions League, almacenando los resultados en un archivo CSV estructurado e integrando la documentación técnica requerida.

---

## 📐 Arquitectura del Proyecto

```
Web Scraper/
│
├── .skills/                 ← Ecosistema de agentes de IA para auditoría y revisión
├── config/                  ← Parámetros de configuración y constantes
│   └── settings.py
│
├── src/                     ← Módulos del scraper
│   ├── api_client.py        ← Peticiones HTTP y manejo de errores
│   ├── parser.py            ← Parseo del JSON y extracción de columnas
│   └── main.py              ← Orquestación principal
│
├── data/                    ← Directorio de salida de datos
│   └── champions_stats.csv  ← Archivo CSV con estadísticas
│
├── docs/                    ← Guías y entregables
│   ├── Claude.md            ← Guía de desarrollo y roadmap para IA
│   └── Practica_Scraper.pdf ← Documento final de la práctica
│
├── requirements.txt         ← Lista de dependencias (requests)
└── README.md                ← Documentación general
```

---

## 🚀 Uso Rápido

1. **Instalación de dependencias:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configuración de Credenciales (.env):**
   Copia el archivo de plantilla y añade tu API Token de Football-Data.org:
   ```bash
   cp .env.example .env
   ```
   Abre `.env` y edita la línea: `FOOTBALL_API_TOKEN=TU_TOKEN_AQUI`.

3. **Ejecución:**
   ```bash
   python -m src.main
   ```

---

## 📊 Datos Extraídos (CSV Output)
El archivo resultante contendrá al menos 20 registros con las siguientes 12 métricas:
- `posicion`, `equipo`, `siglas`, `partidos_jugados`
- `ganados`, `empatados`, `perdidos`, `puntos`
- `goles_favor`, `goles_contra`, `diferencia_goles`, `grupo`

---

*Desarrollado como práctica de Programación Avanzada.*
