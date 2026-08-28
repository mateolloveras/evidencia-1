# Resumen EDA - E-Commerce Sales Analytics

## Estructura
- El dataset tiene **5000 filas** y **12 columnas**.
- Total de valores nulos: **0**. Filas duplicadas: **0**.
- Columna con mas % de nulos: **order_id** (0.0%).
- `order_id` y `customer_id` son identificadores (no se analizan como numeros).

## Variables numericas (describe)
```
                    mean  mediana     std    min     25%     50%      75%      max
quantity            4.04     4.00    2.02   1.00    2.00    4.00     6.00     7.00
unit_price        308.42   309.89  169.26  15.15  161.90  309.89   455.56   599.96
discount            0.18     0.18    0.10   0.00    0.09    0.18     0.27     0.35
delivery_days       6.12     6.00    3.15   1.00    3.00    6.00     9.00    11.00
customer_rating     2.97     3.00    1.16   1.00    2.00    3.00     4.00     5.00
revenue          1021.96   796.65  825.58  11.21  354.53  796.65  1515.69  4119.33
```

Observaciones:
- `quantity`: va de 1 a 7 unidades, es discreta.
- `discount`: proporcion entre 0.00 y 0.35.
- `customer_rating`: puntajes entre 1.0 y 5.0.
- `delivery_days`: entre 1 y 11 dias.
- `revenue`: media 1021.96 vs mediana 796.65 -> distribucion con cola a la derecha (sesgo positivo).
- `revenue` parece ser un campo **derivado**: quantity * unit_price * (1 - discount) reproduce el valor.

## Variables categoricas
- product_category: {'Electronics': 1777, 'Clothing': 1531, 'Home': 969, 'Beauty': 723}
- region: {'West': 1289, 'North': 1276, 'East': 1227, 'South': 1208} (bastante balanceado)
- payment_method: {'Card': 2270, 'COD': 1774, 'Wallet': 956}

## Outliers / cosas raras
- Mirar los boxplots de `revenue` y `unit_price`: los valores altos de revenue
  salen de pedidos con mucha cantidad y precio alto, no parecen errores.
- `order_date` abarca un rango de varios anios con una fecha por dia consecutiva,
  lo que sugiere que las fechas son sinteticas / generadas, no reales.
- No hay nulos ni duplicados: el dataset viene limpio.

## Correlaciones
- Ver `outputs/extra_correlacion.png`.
- `revenue` correlaciona con `quantity` (~0.62) y `unit_price` (~0.68), y algo negativo
  con `discount` (~-0.14): coherente con que es un campo derivado de esas tres.
- El resto de los pares dan correlacion cercana a 0. En particular
  `customer_rating` vs `delivery_days` es ~-0.02: la demora NO explica el rating
  en este dataset (las variables parecen generadas de forma independiente).
