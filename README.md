# 📚 Escuelas y Bibliotecas en Argentina

Análisis de la relación entre Establecimientos Educativos (EE) y Bibliotecas Populares (BP) en los departamentos de la República Argentina.

> Trabajo Práctico 1 — Laboratorio de Datos | FCEyN, UBA — 1er Cuatrimestre 2025  
> **Autores:** Catalina Fiorini · Emanuel Flores García · Mateo D. Williams

---

## 🎯 Objetivo

Explorar si existe una relación entre la cantidad de **establecimientos educativos** y la cantidad de **bibliotecas populares** en cada departamento del país, cruzando además datos de **población** del Censo 2022.

---

## 📁 Estructura del proyecto

```
.
├── Tablas Originales/          # Datasets descargados de fuentes oficiales
│   ├── bibliotecas-populares.csv
│   ├── padron_poblacion.xlsX - Output.csv
│   └── 2025padron_oficial_establecimientos_educativos.csv
│
├── Tablas Modelo/              # Tablas del modelo relacional (output del script)
│   ├── provincia.csv
│   ├── departamento.csv
│   ├── establecimiento.csv
│   ├── nivelEducativo.csv
│   └── biblioteca.csv
│
├── Codigo_TP1_Labo.py          # Script principal
└── README.md
```

---

## 🗃️ Fuentes de datos

| Dataset | Fuente | Descripción |
|---|---|---|
| Establecimientos Educativos | [Padrón Oficial 2022 - argentina.gob.ar](https://www.argentina.gob.ar/educacion/evaluacion-e-informacion-educativa/padron-oficial-de-establecimientos-educativos) | Todos los establecimientos educativos del país |
| Bibliotecas Populares | [datos.gob.ar](https://datos.gob.ar/dataset/cultura-mapa-cultural-espacios-culturales/archivo/cultura_01c6c048-dbeb-44e0-8efa-6944f73715d7) | Padrón de Bibliotecas Populares (CONABIP) |
| Población | [INDEC - Censo 2022](https://www.indec.gob.ar/indec/web/Nivel4-Tema-2-41-165) | Estructura por edad de la población por departamento |

---

## 🧩 Modelo Relacional

El modelo fue diseñado para estar en **3FN** y contiene las siguientes tablas:

- **provincia** (`id_provincia` PK, `nombre`)
- **departamento** (`id_departamento` PK, `nombre`, `id_provincia` FK)
- **establecimiento** (`cueanexo` PK, `id_departamento` FK)
- **nivelEducativo** (`cueanexo` FK, `nivel`) — niveles: Jardín, Primaria, Secundaria, Superior
- **biblioteca** (`nro_conabip` PK, `id_departamento` FK, `año_fundacion`, `mail`)
- **poblacion** (`id_departamento` FK, `grupo_etario`, `cantidad`)

---

## ⚙️ Instalación y uso

### Requisitos

```bash
pip install pandas matplotlib seaborn numpy duckdb
```

### Configuración de rutas

Antes de correr el script, editá las rutas al inicio del archivo `Codigo_TP1_Labo.py` para que apunten a la ubicación de tus datos:

```python
# Línea ~22
Tablas_Originales = "ruta/a/tu/carpeta/Tablas Originales/"
```

### Ejecución

```bash
python Codigo_TP1_Labo.py
```

Al correr el script se generan automáticamente:
- Las tablas del modelo relacional en `Tablas Modelo/`
- Los resultados de las 4 consultas SQL
- Los 4 gráficos de análisis

---

## 📊 Análisis realizados

### Consultas SQL (via DuckDB)
1. Cantidad de EE por nivel educativo y población etaria asociada, por departamento
2. Cantidad de BP fundadas desde 1950, por departamento
3. Cantidad de EE, BP y población total por departamento
4. Dominio de mail más frecuente en las BP de cada departamento

### Visualizaciones
1. **Bar chart** — Cantidad de BP por provincia (orden descendente)
2. **Scatter plot** — Cantidad de EE vs. población, separado por nivel educativo y grupo etario
3. **Boxplot** — Distribución de EE por departamento, ordenado por mediana de provincia
4. **Bar chart agrupado** — BP y EE cada mil habitantes por departamento

---

## 🔍 Principales hallazgos

- **Buenos Aires** lidera ampliamente en cantidad de BP, seguida por Santa Fe y Córdoba.
- La relación máxima encontrada es de aproximadamente **1 BP por cada 55 EE**, en Rosario, Santa Fe.
- **No existe una relación directamente proporcional** entre cantidad de BP/EE y la población del departamento.
- Las BP están subrepresentadas respecto a los EE en casi todos los departamentos, lo que sugiere oportunidades de inversión en infraestructura cultural.
- Algunos departamentos densamente poblados tienen pocos establecimientos, lo que indica centralización en grandes centros urbanos.

---

## 📝 Decisiones metodológicas

- Se eliminaron filas con valores nulos en columnas de relevancia.
- Los grupos etarios asociados a niveles educativos se definieron como:
  - **Jardín:** 0–5 años
  - **Primaria:** 6–12 años
  - **Secundaria:** 13–18 años
  - **Superior:** > 18 años
- Jardín maternal y Jardín de infantes se unificaron en un único nivel **Jardín**.
- Secundario e INET se agruparon bajo **Secundaria**; SNU, SNU-INET y Cursos bajo **Superior**.
- Para las visualizaciones se limitó la cantidad de departamentos mostrados (top 10–15) para mejorar la legibilidad.
