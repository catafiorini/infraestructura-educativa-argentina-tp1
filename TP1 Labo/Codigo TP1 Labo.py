# -*- coding: utf-8 -*-
"""
Integrantes Del Grupo: 
    -Mateo Delgado Williams
    -Catalina Fiorini
    -Emanuel Flores Garcia
"""
#Importamos bibliotecas
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib import ticker
from matplotlib import rcParams
import numpy as np
import duckdb
import seaborn as sns



#%%===========================================================================
# Importamos los datasets que utilizaremos de fuente para resolver los ejercicios propuestos de este trabajo
#=============================================================================
Tablas_Originales = "~/Downloads/TP1 Labo/Tablas Originales/"

bibliotecas = pd.read_csv(Tablas_Originales +"bibliotecas-populares.csv")
Padronpoblacion = pd.read_csv(Tablas_Originales +"padron_poblacion.xlsX - Output.csv")
establecimientos = pd.read_csv(Tablas_Originales+"2025padron_oficial_establecimientos_educativos.csv", sep = ";",header = 5,encoding='latin-1')


#%% # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 
 # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 
# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
 # #                                                                     # #
# #    INICIO SECCION -->     ARMADO DE LAS TABLAS MODELO                 # #
 # #                                                                     # # 
# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
 # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 
# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #

#%%
"""TABLA PROVINCIA """

provincia = pd.DataFrame({"id_provincia": bibliotecas["id_provincia"], "nombre":bibliotecas["provincia"]})
provincia = provincia.drop_duplicates()
provincia = provincia.sort_values(by="nombre")
provincia = provincia.reset_index(drop=True)

provincia.to_csv("provincia.csv")

#%%
"""TABLA DEPARTAMENTO """
departamento = pd.DataFrame({"id_departamento": bibliotecas["id_departamento"], "nombre": bibliotecas["departamento"], "id_provincia": bibliotecas["id_provincia"]})
departamento = departamento.dropna()
departamento = departamento.drop_duplicates()
departamento = departamento.reset_index(drop=True)

departamento.to_csv("departamento.csv")

#%%
"""TABLA ESTABLECIMIENTO"""

establecimiento = pd.DataFrame({"cueanexo": establecimientos["Cueanexo"], "id_departamento": establecimientos["Código de departamento"]})
establecimiento = establecimiento.drop_duplicates()
establecimiento = establecimiento.dropna()
establecimiento = establecimiento.reset_index(drop=True)


establecimiento.to_csv("establecimiento.csv")

#%%
"""TABLA BIBLIOTECA"""

biblioteca = pd.DataFrame({"nro_conabip": bibliotecas["nro_conabip"], "id_departamento": bibliotecas["id_departamento"], "año_fundacion": bibliotecas["fecha_fundacion"], "mail": bibliotecas["mail"]})
biblioteca = biblioteca.drop_duplicates()
biblioteca = biblioteca.dropna() # Descarto los NaN de año fundacion y evito los de mails, por ahora.
biblioteca = biblioteca.reset_index(drop=True)

def soloAño(s):
  return int(s[0]+s[1]+s[2]+s[3])

biblioteca["año_fundacion"] = biblioteca["año_fundacion"].apply(soloAño)

biblioteca.to_csv("biblioteca.csv")
#%%
"""TABLA NIVEL EDUCATIVO"""
nivelEducativo = pd.DataFrame({"cueanexo": establecimientos["Cueanexo"],
                               "J1": establecimientos["Nivel inicial - Jardín maternal"],
                               "J2": establecimientos["Nivel inicial - Jardín de infantes"],
                               "P": establecimientos["Primario"],
                               "S1": establecimientos["Secundario"],
                               "S2": establecimientos["Secundario - INET"],
                               "Sup1": establecimientos["SNU"],
                               "Sup2": establecimientos["SNU - INET"],
                               "Sup3": establecimientos["SNU - Cursos"]})
nivelEducativo = nivelEducativo.fillna(0)
nivelEducativo.head()

columna_a_nivel = {
    'J1': 'Jardin',
    'J2': 'Jardin',
    'P': 'Primaria',
    'S1': 'Secundaria',
    'S2': 'Secundaria',
    'Sup1': 'Superior',
    'Sup2': 'Superior',
    'Sup3': 'Superior'
}

df_largo = nivelEducativo.melt(id_vars='cueanexo', var_name='columna', value_name='valor')

df_largo = df_largo[df_largo['valor'] == 1.0] # Filtro las filas donde hay un 1.0
df_largo['nivel'] = df_largo['columna'].map(columna_a_nivel)
resultado = df_largo[['cueanexo', 'nivel']].reset_index(drop=True)

nivelEducativo = resultado

nivelEducativo.to_csv("nivelEducativo.csv")
#%%
"""TABLA POBLACION"""
def aEnteros(s):
  a = s.replace(" ", "")
  return int(a)

def clasificar_edad(edad):
    if edad <= 5:
        return "0-5"
    elif edad <= 11:
        return "6-11"
    elif edad <= 17:
        return "12-17"
    else:
        return ">18"

def obtengo_id(a):
  s = a[6]+a[7]+a[8]+a[9]+a[10]+a[11]
  return int(s)

def posicionesVacias(s):
  array = []
  a = s.isnull()
  for i in range(len(a)):
    if a[i] == True:
      array.append(i)
    else:
      pass
  return array

def sumaEnRango(n,m,s):
  j=0
  for i in range(n,m+1):
    j = j + s.iloc[i]
  return int(j)

def idx_pares(s):
  array = []
  for i in range(len(s)):
    if i%2 == 0:
      array.append(s[i])
    else:
      pass
  return array

Padronpoblacion.loc[len(Padronpoblacion)] = {"Edad": None, "Casos": None} # Agrego una fila vacia al final, por como hice el codigo.
vacios = posicionesVacias(Padronpoblacion["Edad"]) # Hallo los indices vacios (que funcionan como separadores)
vacios.insert(0,0)

vacios_pares = idx_pares(vacios)

etario = ["0-5", "6-12", "12-18", ">18"]

dfs = []

for n in range(0,len(vacios_pares)+523):  # Itero por cada localidad
  if n % 2 ==0 :
    id_depto = obtengo_id(Padronpoblacion["Edad"][vacios[n]+1])
    p = Padronpoblacion["Casos"][(vacios[n]+2):(vacios[n+1]-1)].apply(aEnteros)

    de0_5 = sumaEnRango(0, 5, p)
    de6_12 = sumaEnRango(6, 11, p)
    de12_18 = sumaEnRango(12, 18, p)
    mas18 = sumaEnRango(18, len(p)-1, p)

    ctd_etario = [de0_5, de6_12, de12_18, mas18]

    df = pd.DataFrame({
        "id_departamento": [id_depto] * len(etario),
        "grupo_etario": etario,
        "cantidad": ctd_etario
    })

    dfs.append(df)
  else:
    pass

df_final = pd.concat(dfs, ignore_index=True)

df_final.to_csv("poblacion.csv")

#%%

#========================FIN DE ARMADO DE TABLA MODELO =============================


#Por Ultimo, mandemos los csvs del modelo relacional a la carpeta Tablas Modelo
biblioteca.to_csv("Tablas Modelo/biblioteca.csv", index=False)
establecimiento.to_csv("Tablas Modelo/establecimiento.csv", index=False)
provincia.to_csv("Tablas Modelo/provincia.csv", index=False)
departamento.to_csv("Tablas Modelo/departamento.csv", index=False)
nivelEducativo.to_csv("Tablas Modelo/nivelEducativo.csv", index= False)


#%% # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 
 # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 
# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
 # #                                                                     # #
# #    INICIO SECCION -->        CONSULTAS SQL                           # #
 # #                                                                     # # 
# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
 # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 
# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #

#IMPORTANTE: NECESARIO CORRER LA SECCION PASADA DEBIDO A QUE SE UTILIZAN VARIABLES DE ESA SECCIÓN


#%%
"""CONVERTIMOS LOS DATAFRAMES EN TABLAS SQL TEMPORALES, ASI SON LISTAs PARA CONSULTAS RAPIDAS CON DUCKDB."""
con = duckdb.connect()
Tablas_Modelo = "~/Downloads/TP1 Labo/Tablas Modelo/"
poblacion = pd.read_csv(Tablas_Modelo+"poblacion.csv")

con.register('biblioteca', biblioteca)
con.register('departamento', departamento)
con.register('establecimiento', establecimiento)
con.register('poblacion', poblacion)
con.register('provincia', provincia)
con.register('nivelEducativo', nivelEducativo)

#%%

"""i) listado que muestra las cantidades de EE de cada nivel educativo (comunes) y la cantidad de habitantes por edad segun los niveles educativos, en cada provincia/departamento"""

consultai= con.execute("""
    SELECT 
        d.nombre AS departamento,
        p.nombre AS provincia,

        COUNT(DISTINCT CASE WHEN ne.nivel = 'Jardin' THEN e.cueanexo END) AS cantidad_jardines,
        SUM(CASE WHEN ne.nivel = 'Jardin' AND po.grupo_etario = '0-5' THEN po.cantidad ELSE 0 END) AS poblacion_jardines,

        COUNT(DISTINCT CASE WHEN ne.nivel = 'Primaria' THEN e.cueanexo END) AS cantidad_primarias,
        SUM(CASE WHEN ne.nivel = 'Primaria' AND po.grupo_etario = '6-12' THEN po.cantidad ELSE 0 END) AS poblacion_primarias,

        COUNT(DISTINCT CASE WHEN ne.nivel = 'Secundaria' THEN e.cueanexo END) AS cantidad_secundarias,
        SUM(CASE WHEN ne.nivel = 'Secundaria' AND po.grupo_etario = '12-18' THEN po.cantidad ELSE 0 END) AS poblacion_secundarias

    FROM departamento d
    LEFT JOIN provincia p ON p.id_provincia = d.id_provincia
    LEFT JOIN establecimiento e ON e.id_departamento = d.id_departamento
    LEFT JOIN niveleducativo ne ON ne.cueanexo = e.cueanexo
    LEFT JOIN poblacion po ON po.id_departamento = d.id_departamento

    GROUP BY d.nombre, p.nombre
""").df()
          
consultai.head()

#%%

"""ii) Listado que muestra las cantidades de bibliotecas populares en cada Departamento"""

consultaii = con.execute("""
SELECT
    p.nombre AS Provincia,
    d.nombre AS Departamento,
    COUNT(b.nro_conabip) AS Cant_BP_Desde_1950
FROM biblioteca b
JOIN departamento d ON b.id_departamento = d.id_departamento
JOIN provincia p ON d.id_provincia = p.id_provincia
WHERE b.año_fundacion >= 1950
GROUP BY p.nombre, d.nombre
ORDER BY Provincia ASC, Cant_BP_Desde_1950 DESC;

""").df()

consultaii.head(12)

consultaii.to_csv("SQL2.csv")
#%%
"""iii) Listado que muestra las cantidades de EE (comunes), cantidades de BP y la poblacion total de habitantes en cada departamento"""

consultaiii = con.execute("""
WITH poblacion_total AS (
    SELECT id_departamento, SUM(cantidad) AS poblacion_total
    FROM poblacion
    GROUP BY id_departamento
),
cant_establecimientos AS (
    SELECT id_departamento, COUNT(DISTINCT cueanexo) AS cant_ee
    FROM establecimiento
    GROUP BY id_departamento
),
cant_bibliotecas AS (
    SELECT id_departamento, COUNT(DISTINCT nro_conabip) AS cant_bp
    FROM biblioteca
    GROUP BY id_departamento
)

SELECT
    prov.nombre AS Provincia,
    depto.nombre AS Departamento,
    COALESCE(e.cant_ee, 0) AS Cant_EE,
    COALESCE(b.cant_bp, 0) AS Cant_BP,
    COALESCE(p.poblacion_total, 0) AS Poblacion
FROM departamento AS depto
JOIN provincia AS prov ON depto.id_provincia = prov.id_provincia
LEFT JOIN cant_establecimientos AS e ON e.id_departamento = depto.id_departamento
LEFT JOIN cant_bibliotecas AS b ON b.id_departamento = depto.id_departamento
LEFT JOIN poblacion_total AS p ON p.id_departamento = depto.id_departamento
ORDER BY Cant_EE DESC, Cant_BP DESC, Provincia ASC, Departamento ASC;


""").df()

consultaiii.head(15)

#%%

"""iv)listado que muestra cual es el dominio de mail que mas se usa en cada departamento"""

consultaiv = con.execute("""
WITH dominio_por_bp AS (
    SELECT
        b.id_departamento,
        d.nombre AS Departamento,
        p.nombre AS Provincia,
        LOWER(SUBSTR(b.mail, INSTR(b.mail, '@') + 1)) AS dominio,
        COUNT(*) AS cantidad
    FROM biblioteca b
    JOIN departamento d ON b.id_departamento = d.id_departamento
    JOIN provincia p ON d.id_provincia = p.id_provincia
    WHERE b.mail IS NOT NULL AND b.mail LIKE '%@%'
    GROUP BY b.id_departamento, d.nombre, p.nombre, dominio
),
dominio_rank AS (
    SELECT *,
           RANK() OVER (PARTITION BY id_departamento ORDER BY cantidad DESC) AS rnk
    FROM dominio_por_bp
)
SELECT
    Provincia,
    Departamento,
    dominio AS Dominio_Mas_Usado
FROM dominio_rank
WHERE rnk = 1
ORDER BY Provincia ASC, Departamento ASC;


""").df()

consultaiv.head()

#===================================FIN CONSULTAS SQL=============================================




#%% # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 
 # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 
# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
 # #                                                                     # #
# #    INICIO SECCION -->       VISUALIZACIONES                          # #
 # #                                                                     # # 
# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #
 # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # 
# # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # # #

#%%
#i)Cantidad de BP por provincia. Mostrarlos ordenados de manera decreciente
#por dicha cantidad.


#voy a armar una consulta sql auxiliar donde departamento y provincia esten juntos 
#para mayoy comidadas a la hora de resolver.

aux= duckdb.query("""
     SELECT DISTINCT departamento.id_provincia,
     id_departamento,
     CASE 
     WHEN provincia.nombre = 'Ciudad Autónoma de Buenos Aires' THEN 'CABA'
     ELSE provincia.nombre
     END AS provinciaName,
     departamento.nombre AS departamentoName 
    FROM provincia, departamento
    WHERE provincia.id_provincia = departamento.id_provincia
    """).to_df()
#a traves de una consulta sql filtro los datos necesarios para hacer el grafico

visualizacion1 = duckdb.query("""
             SELECT aux.provinciaName,
                    COUNT(*) AS CantBP
             FROM biblioteca
             JOIN aux
             ON biblioteca.id_departamento = aux.id_departamento
             GROUP BY aux.provinciaName
             ORDER BY CantBP DESC
             """).to_df()


data = visualizacion1.copy()
# Seleccionar las primeras 10 provincias para mayor claridad de apreciacion
data_plot = data.head(10)
fig, ax = plt.subplots(figsize=(12, 6))  # Agregamos tamaño para mejor visualización
plt.rcParams['font.family'] = 'sans-serif'

#asignamos correctamente 'data'
ax.bar(data=data_plot, x='provinciaName', height='CantBP', color='skyblue', edgecolor='black')

# Título y ejes
ax.set_xlabel('Provincia', fontsize='medium')
ax.set_ylabel('Cantidad de Bibliotecas', fontsize='medium')

# Limites y formato del eje y
ax.set_ylim(0, visualizacion1['CantBP'].max() + 10)

# Eje x mejorado
ax.set_xticklabels(visualizacion1['provinciaName'], rotation=45, ha='right', fontsize=9)
ax.tick_params(axis='x')

# Mostrar etiquetas encima de las barras
ax.bar_label(ax.containers[0], fontsize=8)

# Ajuste final para que no se solape el gráfico
plt.tight_layout()
plt.show()

#%%
#ii) Graficar la cantidad de EE de los departamentos en función de la población,
# separando por nivel educativo y su correspondiente grupo etario
# (identificándolos por colores).


# Preparar los datos por nivel educativo

jardin = consultai[['departamento', 'cantidad_jardines', 'poblacion_jardines']].copy()
jardin['nivel'] = 'Jardin'
jardin['grupo_etario'] = '0-5'
jardin.rename(columns={
    'cantidad_jardines': 'cantidad_ee',
    'poblacion_jardines': 'poblacion'
}, inplace=True)

primaria = consultai[['departamento', 'cantidad_primarias', 'poblacion_primarias']].copy()
primaria['nivel'] = 'Primaria'
primaria['grupo_etario'] = '6-12'
primaria.rename(columns={
    'cantidad_primarias': 'cantidad_ee',
    'poblacion_primarias': 'poblacion'
}, inplace=True)

secundaria = consultai[['departamento', 'cantidad_secundarias', 'poblacion_secundarias']].copy()
secundaria['nivel'] = 'Secundaria'
secundaria['grupo_etario'] = '12-18'
secundaria.rename(columns={
    'cantidad_secundarias': 'cantidad_ee',
    'poblacion_secundarias': 'poblacion'
}, inplace=True)

# Combinar todo
df_plot = pd.concat([jardin, primaria, secundaria])

# Graficar
plt.figure(figsize=(10, 8))
sns.scatterplot(
    data=df_plot,
    x='poblacion',
    y='cantidad_ee',
    hue='nivel',
    style='grupo_etario',
    s=200
)
#plt.title('Cantidad de EE vs. Población por Nivel Educativo y Grupo Etario')
plt.xlabel("Población (Millones de personas)")
plt.ylabel('Cantidad de Establecimientos Educativos')
plt.xlim(-20_000, 1_500_000) # Limitar eje X hasta 1.5 millones, dejando de lado tres datos que no son de gran relevancia
plt.ylim(-10,400) # dejando dos datos afuera
plt.grid(True)
plt.tight_layout()
plt.show()

#%%
#3)Realizar un boxplot por cada provincia, de la cantidad de EE por cada
#departamento de la provincia. Mostrar todos los boxplots en una misma
#figura, ordenados por la mediana de cada provincia.

ejercicio3= duckdb.query("""
            SELECT CASE 
            WHEN p.nombre = 'Ciudad Autónoma de Buenos Aires' THEN 'CABA'
            ELSE p.nombre
            END AS provinciaName,
                   d.nombre AS depaName,
                   COUNT(DISTINCT e.cueanexo) AS Cant_EE
            FROM provincia p
            LEFT JOIN departamento d
            ON d.id_provincia=p.id_provincia
            LEFT JOIN establecimiento e
            ON d.id_departamento=e.id_departamento
            GROUP BY depaName, provinciaName
            """).to_df()


# Configuración de estilo
rcParams['font.family'] = 'sans-serif'
rcParams['axes.spines.right'] = False
rcParams['axes.spines.left'] = True
rcParams['axes.spines.top'] = False
rcParams['axes.spines.bottom'] = False

# Ordenar provincias por mediana de EE por departamento
orden_provincias = (
    ejercicio3.groupby("provinciaName")["Cant_EE"]
    .median()
    .sort_values()
    .index
)

# Convertir la columna provinciaName a tipo categórico ordenado
ejercicio3["provinciaName"] = pd.Categorical(
    ejercicio3["provinciaName"],
    categories=orden_provincias,
    ordered=True
)

# Ordenar el DataFrame por esa columna
ejercicio3 = ejercicio3.sort_values("provinciaName")
# Crear boxplot
fig, ax = plt.subplots(figsize=(10, 8))

ejercicio3.boxplot(
    by="provinciaName",
    column="Cant_EE",
    ax=ax,
    grid=False,
    showmeans=True,
    patch_artist=True,
    positions=range(len(orden_provincias)),
)

# Reordenar etiquetas del eje x
ax.set_xticklabels(orden_provincias, rotation=45, ha='right')

# Título y etiquetas
fig.suptitle('')
ax.set_title('')
ax.set_xlabel('Provincia,')
ax.set_ylabel('Cantidad de EE')


# Formato de eje Y
ax.set_xticklabels(ax.get_xticklabels(), rotation=45, ha='right')
ax.yaxis.set_major_formatter(ticker.StrMethodFormatter("{x:,.0f}"))

# Ajustes finales
ax.set_ylim(-100, 1770)
plt.tight_layout()
plt.show()

#%%
#4)Relación entre la cantidad de BP cada mil habitantes y de EE cada mil
# habitantes por departamento.

ejercicio4 = duckdb.query("""
             SELECT departamento.id_departamento,
                    departamento.nombre AS Localidad,
                    COUNT(DISTINCT biblioteca.nro_conabip) AS Cant_BP,
                    COUNT(DISTINCT establecimiento.cueanexo) AS Cant_EE,
                    MAX(poblacion.cantidad) AS Poblacion
             FROM departamento
             LEFT JOIN biblioteca
             ON biblioteca.id_departamento = departamento.id_departamento
             LEFT JOIN establecimiento
             ON establecimiento.id_departamento = departamento.id_departamento
             LEFT JOIN poblacion
             ON poblacion.id_departamento = departamento.id_departamento
             GROUP BY departamento.id_departamento, departamento.nombre
             """).to_df()
             
print(ejercicio4)

data = ejercicio4.copy()
data['BP por mil hab'] = (data['Cant_BP'] / data['Poblacion']) * 1000
data['EE por mil hab'] = (data['Cant_EE'] / data['Poblacion']) * 1000

# Seleccionar las primeras 30 localidades para mayor claridad por 
#lo contrario no se podria hacer un analisis apreciable ya que hay 
#demasiadas localidades en el pais.
data_plot = data.head(15)

# Configurar estilo y posiciones
plt.rcParams['font.family'] = 'sans-serif'
fig, ax = plt.subplots(figsize=(10, 8))

x = np.arange(len(data_plot['Localidad']))
width = 0.35

# Crear gráfico de barras agrupadas
bp = ax.bar(x - width/2, data_plot['BP por mil hab'], width, label='BP por mil hab', color='skyblue')
ee = ax.bar(x + width/2, data_plot['EE por mil hab'], width, label='EE por mil hab', color='coral')

# Etiquetas y título
ax.set_xlabel('Departamento')
ax.set_ylabel('Cantidad por mil habitantes')
ax.set_xticks(x)
ax.set_xticklabels(data_plot['Localidad'], rotation=45, ha='right')
ax.set_xlim(-1, len(data_plot['Localidad']))
ax.set_ylim(0, max(data_plot['EE por mil hab'].max(), data_plot['BP por mil hab'].max()) + 0.5)
ax.legend()

# Mostrar el gráfico
plt.tight_layout()
plt.show()



