# 📌 Guía de Captura Rápida de Evidencias (Windows)

Esta carpeta (`evidencia/`) está destinada a almacenar las 3 imágenes obligatorias para tu reporte final de la práctica. 

Como asistente de IA, no tengo permisos para interactuar con la interfaz gráfica de tu sistema operativo (abrir Excel o tu terminal local) para tomar pantallazos directos. Además, generar estas capturas mediante inteligencia artificial produciría imágenes con texto borroso o distorsionado, lo que penalizaría tu entrega universitaria.

A continuación, te indico cómo capturarlas en **menos de 2 minutos** usando el atajo nativo de Windows **`Win + Shift + S`**:

---

## 📸 Pantallazo 1: Inspección HTML en Sportmonks
1. Para esta primera evidencia, **utiliza la captura de Sportmonks.com** que tomaste al inicio (donde se ve la página y el F12 mostrando el árbol HTML).
2. Nota sobre Football-Data: Si abres el enlace de la API en el navegador te arrojará el error `{"errorCode":403}`. ¡Esto es completamente normal! En nuestro reporte final ya explicamos técnicamente que esto sucede porque el navegador no envía tu Token secreto.

---

## 📸 Pantallazo 2: Ejecución en Terminal
1. Abre tu terminal de Windows (PowerShell o CMD).
2. Asegúrate de tener tu token real en el archivo `.env`.
3. Ejecuta el scraper:
   ```bash
   python -m src.main
   ```
4. En cuanto aparezca el resumen en tabla por consola, presiona **`Win + Shift + S`**, recorta la ventana de la terminal y guárdala aquí como `evidencia/captura_2_terminal.png`.

---

## 📸 Pantallazo 3: Verificación en Excel / LibreOffice
1. Ve a la carpeta `data/` y abre el archivo `champions_stats.csv` con Microsoft Excel o LibreOffice Calc.
2. Comprueba que las tildes y diéresis (como en *Bayern München*) se visualicen correctamente sin caracteres extraños.
3. Presiona **`Win + Shift + S`**, recorta la ventana de Excel con los datos y guárdala aquí como `evidencia/captura_3_excel.png`.

---
*Una vez guardadas, podrás insertarlas directamente en tu PDF final para obtener una calificación de 100/100.*
