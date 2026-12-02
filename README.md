# Diagnóstico de sobrecalentamiento en consolas de videojuegos

Proyecto de curso de Introducción a la Inteligencia Artificial (Universidad de Pinar del Río, curso 2026–2027). Clasificación multiclase supervisada para sugerir la causa más probable de una falla térmica en una consola, con comparación de cuatro algoritmos.

## Contenido

- `informe/`: informe del proyecto (Word).
- `app/`: aplicación web en un único archivo HTML. Ábrelo con doble clic en el navegador; no necesita instalación ni internet.
- `generador/`: script de Python que genera los datos y el CSV resultante, con semilla fija.

## Cómo reproducir los resultados

Opción 1, desde el navegador: abre `app/diagnostico_sobrecalentamiento.html`, deja la semilla en 42 y el número de casos en 2000, y pulsa "Ejecutar experimento".

Opción 2, desde Python (solo genera los datos):

```bash
cd generador
python generar_dataset.py --n 2000 --semilla 42 --salida dataset_sobrecalentamiento.csv
```

Requiere Python 3. El script usa solo la biblioteca estándar.

## Notas sobre los datos

Los datos son sintéticos. Se generan con un algoritmo propio basado en relaciones físico-técnicas descritas en el informe, con ruido, solapamiento entre síntomas, fallos concurrentes y etiquetas erróneas. No corresponden a registros reales de ningún taller.

## Uso de herramientas de IA

Parte del código y de la redacción se hizo con asistencia de Claude (Anthropic). El detalle está en la declaración del informe.
