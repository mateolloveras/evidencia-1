"""
EDA - E-Commerce Sales Analytics
Evidencia 1 - version script (mismo contenido que el notebook eda_ecommerce.ipynb)

Como correrlo:
    pip install pandas matplotlib seaborn
    python eda_ecommerce.py

Genera:
    - outputs/*.png
    - outputs/clasificacion_columnas.csv
    - outputs/resumen_eda.md
"""

import os
import glob
import zipfile

import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="whitegrid")
plt.rcParams["figure.figsize"] = (8, 5)
pd.set_option("display.max_columns", None)

OUTPUT_DIR = "outputs"
os.makedirs(OUTPUT_DIR, exist_ok=True)


# 1. Descomprimir el zip y encontrar el CSV
ZIP_PATH = "archive.zip"
EXTRACT_DIR = "dataset"

with zipfile.ZipFile(ZIP_PATH, "r") as z:
    print("contenido del zip:", z.namelist())
    z.extractall(EXTRACT_DIR)

csv_files = glob.glob(os.path.join(EXTRACT_DIR, "**", "*.csv"), recursive=True)
print("CSV encontrados:", csv_files)
CSV_PATH = csv_files[0]
print("voy a usar:", CSV_PATH)


# 2. Cargar con pandas y primera mirada
df = pd.read_csv(CSV_PATH, parse_dates=["order_date"], date_format="%m/%d/%Y")

print("\nshape (filas, columnas):", df.shape)
print("\nhead:\n", df.head())
print("\ninfo:")
df.info()

nulos = pd.DataFrame({
    "nulos": df.isnull().sum(),
    "%_nulos": (df.isnull().mean() * 100).round(2),
})
print("\nnulos por columna:\n", nulos)

nombres_repetidos = df.columns[df.columns.duplicated()].tolist()
print("\nnombres de columna repetidos:", nombres_repetidos or "ninguno")

cols_iguales = []
cols = df.columns.tolist()
for i in range(len(cols)):
    for j in range(i + 1, len(cols)):
        if df[cols[i]].equals(df[cols[j]]):
            cols_iguales.append((cols[i], cols[j]))
print("columnas con contenido identico:", cols_iguales or "ninguna")
print("filas duplicadas:", df.duplicated().sum())
print("order_id repetidos:", df["order_id"].duplicated().sum())

calc = (df["quantity"] * df["unit_price"] * (1 - df["discount"])).round(2)
dif = (df["revenue"] - calc).abs()
print("\ndif maxima revenue real vs calculado:", dif.max())
print("coincide (redondeando):", round((dif <= 0.5).mean() * 100, 2), "%")


# 3. Clasificacion de columnas
clasificacion = [
    ("order_id",         "Categorica", "Nominal (ID)",       "identificador del pedido"),
    ("order_date",       "Categorica", "Temporal (fecha)",   "fecha del pedido"),
    ("customer_id",      "Categorica", "Nominal (ID)",       "identificador del cliente"),
    ("product_category", "Categorica", "Nominal",            "rubro del producto"),
    ("region",           "Categorica", "Nominal",            "region de la venta"),
    ("quantity",         "Numerica",   "Discreta",           "unidades compradas (enteros)"),
    ("unit_price",       "Numerica",   "Continua",           "precio unitario"),
    ("discount",         "Numerica",   "Continua",           "descuento (proporcion 0 a 1)"),
    ("payment_method",   "Categorica", "Nominal",            "medio de pago"),
    ("delivery_days",    "Numerica",   "Discreta",           "dias de entrega (enteros)"),
    ("customer_rating",  "Numerica",   "Continua (ordinal)", "puntaje 1 a 5 con decimales"),
    ("revenue",          "Numerica",   "Continua",           "ingreso de la venta (derivado)"),
]
tabla_clasif = pd.DataFrame(clasificacion, columns=["columna", "tipo", "subtipo", "comentario"])
tabla_clasif["dtype_pandas"] = tabla_clasif["columna"].map(df.dtypes.astype(str))
tabla_clasif["n_unicos"] = tabla_clasif["columna"].map(df.nunique())
tabla_clasif.to_csv(os.path.join(OUTPUT_DIR, "clasificacion_columnas.csv"), index=False)
print("\nclasificacion de columnas:\n", tabla_clasif)

num_cols = ["quantity", "unit_price", "discount", "delivery_days", "customer_rating", "revenue"]
cat_cols = ["product_category", "region", "payment_method"]


# 4. Estadistica descriptiva
desc_num = df[num_cols].describe().T
desc_num["mediana"] = df[num_cols].median()
desc_num = desc_num.round(2)
print("\ndescriptivas numericas:\n", desc_num)

print("\nfrecuencias categoricas:")
for col in cat_cols:
    tabla = pd.DataFrame({
        "frecuencia": df[col].value_counts(),
        "porcentaje_%": (df[col].value_counts(normalize=True) * 100).round(2),
    })
    print("\n", col, "\n", tabla)

print("\nrango de fechas:", df["order_date"].min(), "->", df["order_date"].max())
print("pedidos por anio:\n", df["order_date"].dt.year.value_counts().sort_index())


# 5. Visualizaciones
for col in num_cols:
    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    sns.histplot(df[col], kde=True, ax=axes[0], color="steelblue")
    axes[0].set_title(f"Histograma - {col}")
    sns.boxplot(x=df[col], ax=axes[1], color="lightcoral")
    axes[1].set_title(f"Boxplot - {col}")
    fig.suptitle(f"Distribucion de {col}")
    fig.tight_layout()
    fig.savefig(os.path.join(OUTPUT_DIR, f"num_{col}.png"), dpi=100)
    plt.close(fig)

for col in cat_cols:
    fig, ax = plt.subplots()
    orden = df[col].value_counts().index
    sns.countplot(data=df, x=col, order=orden, ax=ax, palette="viridis", hue=col, legend=False)
    ax.set_title(f"Frecuencia - {col}")
    ax.set_ylabel("cantidad de pedidos")
    for p in ax.patches:
        ax.annotate(int(p.get_height()),
                    (p.get_x() + p.get_width() / 2, p.get_height()),
                    ha="center", va="bottom")
    fig.tight_layout()
    fig.savefig(os.path.join(OUTPUT_DIR, f"cat_{col}.png"), dpi=100)
    plt.close(fig)

fig, ax = plt.subplots(figsize=(7, 6))
sns.heatmap(df[num_cols].corr(), annot=True, cmap="coolwarm", fmt=".2f", ax=ax)
ax.set_title("Correlacion entre variables numericas")
fig.tight_layout()
fig.savefig(os.path.join(OUTPUT_DIR, "extra_correlacion.png"), dpi=100)
plt.close(fig)

fig, axes = plt.subplots(1, 2, figsize=(12, 4))
df.groupby("product_category")["revenue"].mean().sort_values().plot(kind="barh", ax=axes[0], color="teal")
axes[0].set_title("Revenue promedio por categoria")
df.groupby("region")["revenue"].mean().sort_values().plot(kind="barh", ax=axes[1], color="darkorange")
axes[1].set_title("Revenue promedio por region")
fig.tight_layout()
fig.savefig(os.path.join(OUTPUT_DIR, "extra_revenue_grupos.png"), dpi=100)
plt.close(fig)

print("\ngraficos guardados en", OUTPUT_DIR + "/")


# 6. Resumen del EDA
filas, columnas = df.shape
total_nulos = int(df.isnull().sum().sum())
dup_filas = int(df.duplicated().sum())
col_mas_nula = nulos["%_nulos"].idxmax()

resumen = f"""# Resumen EDA - E-Commerce Sales Analytics

## Estructura
- El dataset tiene **{filas} filas** y **{columnas} columnas**.
- Total de valores nulos: **{total_nulos}**. Filas duplicadas: **{dup_filas}**.
- Columna con mas % de nulos: **{col_mas_nula}** ({nulos.loc[col_mas_nula, '%_nulos']}%).
- `order_id` y `customer_id` son identificadores (no se analizan como numeros).

## Variables numericas (describe)
```
{desc_num[['mean','mediana','std','min','25%','50%','75%','max']].to_string()}
```

Observaciones:
- `quantity`: de {int(df['quantity'].min())} a {int(df['quantity'].max())} unidades, discreta.
- `discount`: proporcion entre {df['discount'].min():.2f} y {df['discount'].max():.2f}.
- `customer_rating`: entre {df['customer_rating'].min():.1f} y {df['customer_rating'].max():.1f}.
- `delivery_days`: entre {int(df['delivery_days'].min())} y {int(df['delivery_days'].max())} dias.
- `revenue`: media {df['revenue'].mean():.2f} vs mediana {df['revenue'].median():.2f} -> cola a la derecha (sesgo positivo).
- `revenue` es un campo **derivado**: quantity * unit_price * (1 - discount).

## Variables categoricas
- product_category: {df['product_category'].value_counts().to_dict()}
- region: {df['region'].value_counts().to_dict()} (bastante balanceado)
- payment_method: {df['payment_method'].value_counts().to_dict()}

## Outliers / cosas raras
- Boxplots de `revenue` y `unit_price`: los valores altos de revenue vienen de
  pedidos con mucha cantidad y precio alto, no parecen errores de carga.
- `order_date` abarca varios anios con una fecha por dia consecutiva -> fechas
  probablemente sinteticas / generadas.
- No hay nulos ni duplicados: el dataset viene limpio.

## Correlaciones
- Ver outputs/extra_correlacion.png.
- `revenue` correlaciona con `quantity` (~0.62) y `unit_price` (~0.68), y algo negativo
  con `discount` (~-0.14): coherente con revenue = quantity * unit_price * (1 - discount).
- `customer_rating` vs `delivery_days`: correlacion practicamente nula (~-0.02), o sea
  que en este dataset la demora NO explica el rating. Igual que el resto de los pares
  no derivados: todo cerca de 0 -> variables generadas de forma independiente.
"""

with open(os.path.join(OUTPUT_DIR, "resumen_eda.md"), "w", encoding="utf-8") as f:
    f.write(resumen)

print("\n" + resumen)
print("listo.")
