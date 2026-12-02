"""
Generador de casos sintéticos para el diagnóstico de sobrecalentamiento
en consolas de videojuegos (Proyecto de Curso - Introducción a la IA).

Cada caso se genera a partir de una causa raíz (clase C1..C5) con
distribuciones inspiradas en el comportamiento físico descrito en el
informe. Para evitar un problema circular (el modelo aprendiendo solo
las reglas del generador), se añaden:
  - ruido gaussiano en las mediciones,
  - solapamiento sintomático (un mismo síntoma aparece en varias causas),
  - fallos concurrentes (una causa secundaria en una fracción de casos),
  - etiquetas ruidosas (una fracción pequeña de casos con clase mal asignada),
  - desbalance realista (las fallas electrónicas son las menos frecuentes).

Uso:
    python generar_dataset.py --n 2000 --semilla 42 --salida dataset.csv
"""

import argparse
import csv
import random

CLASES = {
    "C1": "obstruccion_polvo",
    "C2": "pasta_termica_degradada",
    "C3": "fallo_ventilador",
    "C4": "entorno_uso",
    "C5": "falla_electronica",
}

# Desbalance realista: el polvo es lo más frecuente, la electrónica lo menos.
PRIORES = {"C1": 0.35, "C2": 0.22, "C3": 0.18, "C4": 0.15, "C5": 0.10}

MODELOS = ["PS4", "PS5", "Xbox One", "Xbox Series", "Switch"]
# Consolas más antiguas tienden a tener diseños térmicos menos eficientes.
PESO_MODELO_ANTIGUO = {"PS4": 1.3, "Xbox One": 1.3, "PS5": 1.0,
                       "Xbox Series": 1.0, "Switch": 0.8}

SINTOMAS = ["ruido_alto", "caida_fps", "mensaje_sobrecalentamiento", "apagado_brusco"]
PERFILES_RUIDO = ["normal", "turbina_maxima", "intermitente", "mecanico_rozamiento"]


def _elegir(rng, opciones, pesos):
    """Elige una opción según pesos (sin depender de numpy)."""
    total = sum(pesos)
    r = rng.random() * total
    acum = 0.0
    for opcion, peso in zip(opciones, pesos):
        acum += peso
        if r <= acum:
            return opcion
    return opciones[-1]


def _clip(valor, minimo, maximo):
    return max(minimo, min(maximo, valor))


def generar_caso(rng, causa):
    """Genera las variables observables de un caso dada su causa raíz."""
    modelo = _elegir(rng, MODELOS, [PESO_MODELO_ANTIGUO[m] for m in MODELOS])
    es_antiguo = modelo in ("PS4", "Xbox One")

    # Valores base según la causa; el ruido gaussiano se suma después.
    if causa == "C1":  # polvo: acumulación lenta, sin mantenimiento
        antiguedad = rng.gauss(36 if es_antiguo else 24, 14)
        meses_mant = rng.gauss(22, 8)
        temp_escape = rng.gauss(44, 4)
        tiempo_fallo = rng.gauss(38, 12)
        p_ruido = [0.2, 0.35, 0.15, 0.3]
        p_sintoma = [0.4, 0.4, 0.15, 0.05]
        p_entorno = 0.45
    elif causa == "C2":  # pasta térmica seca: calor alto y sostenido
        antiguedad = rng.gauss(40 if es_antiguo else 28, 14)
        meses_mant = rng.gauss(30, 10)
        temp_escape = rng.gauss(40, 4)
        tiempo_fallo = rng.gauss(25, 9)
        p_ruido = [0.3, 0.3, 0.2, 0.2]
        p_sintoma = [0.15, 0.45, 0.35, 0.05]
        p_entorno = 0.35
    elif causa == "C3":  # ventilador: ruido mecánico y RPM bajas
        antiguedad = rng.gauss(42 if es_antiguo else 30, 15)
        meses_mant = rng.gauss(18, 9)
        temp_escape = rng.gauss(37, 3.5)
        tiempo_fallo = rng.gauss(20, 8)
        p_ruido = [0.05, 0.25, 0.2, 0.5]
        p_sintoma = [0.45, 0.35, 0.15, 0.05]
        p_entorno = 0.3
    elif causa == "C4":  # entorno/uso: sin fallo interno, solo mal ambiente
        antiguedad = rng.gauss(20, 12)
        meses_mant = rng.gauss(10, 7)
        temp_escape = rng.gauss(41, 3.5)
        tiempo_fallo = rng.gauss(70, 20)
        p_ruido = [0.2, 0.6, 0.15, 0.05]
        p_sintoma = [0.2, 0.5, 0.3, 0.0]
        p_entorno = 0.92
    else:  # C5: electrónica/sensores, fallos abruptos
        antiguedad = rng.gauss(35, 15)
        meses_mant = rng.gauss(14, 9)
        temp_escape = rng.gauss(36, 5)  # lecturas erráticas
        tiempo_fallo = rng.gauss(8, 5)
        p_ruido = [0.6, 0.2, 0.15, 0.05]
        p_sintoma = [0.05, 0.1, 0.2, 0.65]
        p_entorno = 0.3

    # Fallos concurrentes: en ~15 % de casos aparece una causa secundaria
    # que modifica las mediciones (p. ej., polvo + pasta seca).
    if rng.random() < 0.15:
        secundaria = rng.choice([c for c in CLASES if c != causa])
        if secundaria == "C1":
            meses_mant += rng.gauss(10, 4)
            temp_escape += rng.gauss(3, 1.5)
        elif secundaria == "C2":
            temp_escape += rng.gauss(4, 1.5)
            tiempo_fallo -= rng.gauss(5, 2)
        elif secundaria == "C3":
            p_ruido = [0.05, 0.25, 0.2, 0.5]
        elif secundaria == "C5":
            tiempo_fallo -= rng.gauss(3, 2)

    # Ruido de medición (sensor, condiciones del taller).
    antiguedad = _clip(round(antiguedad + rng.gauss(0, 2)), 1, 120)
    meses_mant = _clip(round(meses_mant + rng.gauss(0, 1.5)), 0, 96)
    temp_escape = round(_clip(temp_escape + rng.gauss(0, 1.0), 20, 70), 1)
    tiempo_fallo = round(_clip(tiempo_fallo + rng.gauss(0, 2.0), 0.5, 240), 1)

    entorno = 1 if rng.random() < p_entorno else 0
    ruido = _elegir(rng, PERFILES_RUIDO, p_ruido)
    sintoma = _elegir(rng, SINTOMAS, p_sintoma)

    return {
        "modelo_consola": modelo,
        "antiguedad_meses": antiguedad,
        "meses_ultimo_mantenimiento": meses_mant,
        "tiempo_hasta_fallo_min": tiempo_fallo,
        "sintoma_principal": sintoma,
        "perfil_ruido_ventilador": ruido,
        "temperatura_escape_c": temp_escape,
        "entorno_ventilado": entorno,
    }


def generar_dataset(n, semilla):
    rng = random.Random(semilla)
    clases = list(PRIORES.keys())
    pesos = [PRIORES[c] for c in clases]
    filas = []
    for i in range(n):
        causa = _elegir(rng, clases, pesos)
        caso = generar_caso(rng, causa)
        # Etiquetas ruidosas: ~3 % de casos con clase asignada erróneamente
        # (error humano en el registro del taller).
        etiqueta = causa
        if rng.random() < 0.03:
            etiqueta = rng.choice([c for c in clases if c != causa])
        caso["id"] = i + 1
        caso["causa_raiz"] = etiqueta
        filas.append(caso)
    return filas


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--n", type=int, default=2000, help="número de casos")
    parser.add_argument("--semilla", type=int, default=42, help="semilla para reproducibilidad")
    parser.add_argument("--salida", type=str, default="dataset_sobrecalentamiento.csv")
    args = parser.parse_args()

    filas = generar_dataset(args.n, args.semilla)
    columnas = ["id", "modelo_consola", "antiguedad_meses", "meses_ultimo_mantenimiento",
                "tiempo_hasta_fallo_min", "sintoma_principal", "perfil_ruido_ventilador",
                "temperatura_escape_c", "entorno_ventilado", "causa_raiz"]
    with open(args.salida, "w", newline="", encoding="utf-8") as f:
        escritor = csv.DictWriter(f, fieldnames=columnas)
        escritor.writeheader()
        escritor.writerows(filas)

    conteo = {}
    for fila in filas:
        conteo[fila["causa_raiz"]] = conteo.get(fila["causa_raiz"], 0) + 1
    print(f"Generados {len(filas)} casos en {args.salida} (semilla={args.semilla})")
    for clave in sorted(conteo):
        print(f"  {clave} ({CLASES[clave]}): {conteo[clave]}")


if __name__ == "__main__":
    main()
