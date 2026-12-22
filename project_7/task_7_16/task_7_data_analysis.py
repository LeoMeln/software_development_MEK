# -*- coding: utf-8 -*-
"""
task_7_data_analysis.py — итоговое задание модуля 7.
Pipeline: psycopg2 -> SQL -> DataFrame -> метрики -> matplotlib -> выводы и аномалии.
График сохраняется рядом со скриптом.
"""

import os
import numpy as np
import pandas as pd
import psycopg2
import matplotlib
matplotlib.use("Agg")            # запуск через !python, без GUI
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
DB = dict(host="localhost", port="5432",
          user="student", password="student", database="student_task")

# ---------- 1-2. Подключение и извлечение данных ----------
conn = None
try:
    conn = psycopg2.connect(**DB)
    print("Подключение установлено:", DB["database"])

    df = pd.read_sql("""
        SELECT p.id AS product_id, p.name AS product_name, p.category,
               pr.price, pr.created_at
        FROM prices pr
        JOIN products p ON pr.product_id = p.id
        ORDER BY p.id, pr.created_at
    """, conn)

    df_sup = pd.read_sql("""
        SELECT p.id AS product_id, count(s.id) AS supplier_count
        FROM products p
        LEFT JOIN suppliers s ON s.product_id = p.id
        GROUP BY p.id
    """, conn)

    df_check = pd.read_sql("""
        SELECT p.id, p.name, p.category,
               (SELECT count(*) FROM prices pr WHERE pr.product_id = p.id) AS prices_cnt,
               (SELECT count(*) FROM suppliers s WHERE s.product_id = p.id) AS sup_cnt
        FROM products p
        ORDER BY p.id
    """, conn)
finally:
    if conn is not None:
        conn.close()
        print("Соединение закрыто")

df["price"] = df["price"].astype(float)
s = df["price"]

# ---------- 3. Метрики ----------
mean_p, median_p, std_p = s.mean(), s.median(), s.std()
q1, q3 = s.quantile([0.25, 0.75])
iqr = q3 - q1
low_fence, up_fence = q1 - 1.5 * iqr, q3 + 1.5 * iqr
outliers = df[(df["price"] < low_fence) | (df["price"] > up_fence)]

print("\n=== Метрики по ценам ===")
for name, val in [("Среднее", mean_p), ("Медиана", median_p), ("Ст. отклонение", std_p),
                  ("Q1", q1), ("Q3", q3), ("IQR", iqr)]:
    print(f"{name:<16}{val:>14,.2f} руб.")
print(f"Границы выбросов: [{low_fence:,.2f}; {up_fence:,.2f}]")
print(f"Выбросов по 1.5 x IQR: {len(outliers)}")

by_cat = (df.groupby("category")
            .agg(records=("price", "count"),
                 avg_price=("price", "mean"),
                 med_price=("price", "median"),
                 std_price=("price", "std"))
            .round(2)
            .sort_values("avg_price", ascending=False))

# ---------- 4. Визуализация ----------
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.alpha": 0.3})

fig = plt.figure(figsize=(17, 11))
fig.suptitle("Анализ базы student_task: products + prices + suppliers",
             fontsize=15, fontweight="bold")
gs = gridspec.GridSpec(2, 3, figure=fig, height_ratios=[4, 3],
                       width_ratios=[2, 2, 1.6], hspace=0.42, wspace=0.32)
ax1 = fig.add_subplot(gs[0, 0])
ax2 = fig.add_subplot(gs[0, 1])
ax3 = fig.add_subplot(gs[0, 2])
ax4 = fig.add_subplot(gs[1, 0:2])
ax5 = fig.add_subplot(gs[1, 2])

# График 1. Histogram: форма распределения непрерывной переменной
ax1.hist(s, bins=20, color="#4C72B0", edgecolor="white", alpha=0.85)
ax1.axvline(mean_p, color="#E63946", lw=2, ls="--", label=f"Среднее = {mean_p:,.0f}")
ax1.axvline(median_p, color="#2A9D8F", lw=2, ls="-.", label=f"Медиана = {median_p:,.0f}")
ax1.set_xlabel("Цена, руб."); ax1.set_ylabel("Количество записей")
ax1.set_title("1. Распределение цен (Histogram)\nобоснование: форма распределения", fontsize=10, fontweight="bold")
ax1.legend(fontsize=8)

# График 2. Boxplot: сравнение категорий, медианы, разброс, выбросы
cats = list(by_cat.index)
data_by_cat = [df.loc[df["category"] == c, "price"].values for c in cats]
bp = ax2.boxplot(data_by_cat, patch_artist=True, widths=0.55,
                 medianprops=dict(color="white", lw=2),
                 flierprops=dict(marker="o", ms=4, markerfacecolor="#E63946"))
palette = plt.cm.tab10.colors
for patch, col in zip(bp["boxes"], palette):
    patch.set_facecolor(col); patch.set_alpha(0.8)
ax2.set_xticks(range(1, len(cats) + 1))
ax2.set_xticklabels(cats, rotation=45, ha="right", fontsize=7.5)
ax2.set_ylabel("Цена, руб.")
ax2.set_title("2. Цены по категориям (Boxplot)\nобоснование: сравнение групп и выбросы", fontsize=10, fontweight="bold")

# График 3. ECDF: точное чтение квантилей
xs = np.sort(s.values)
ys = np.arange(1, len(xs) + 1) / len(xs)
ax3.step(xs, ys, where="post", color="#4C72B0", lw=2)
for p, col, lbl in [(0.25, "#F4A261", "Q1"), (0.5, "#2A9D8F", "медиана"), (0.75, "#8172B2", "Q3")]:
    xv = s.quantile(p)
    ax3.plot([xv, xv], [0, p], color=col, ls=":", lw=1.5)
    ax3.plot([0, xv], [p, p], color=col, ls=":", lw=1.5)
    ax3.text(xv, p + 0.03, f"{lbl}\n{xv:,.0f}", fontsize=7.5, color=col)
ax3.set_xlabel("Цена, руб."); ax3.set_ylabel("Доля записей F(x)")
ax3.set_ylim(0, 1.05)
ax3.set_title("3. Кумулятивная доля (ECDF)\nобоснование: квантили читаются точно", fontsize=10, fontweight="bold")

# График 4. Bar + Line: средняя цена по категориям и объём данных
x = np.arange(len(by_cat))
bars = ax4.bar(x, by_cat["avg_price"], width=0.45, color="#55A868",
               edgecolor="white", label="Средняя цена")
ax4b = ax4.twinx()
ax4b.plot(x, by_cat["records"], color="#E63946", marker="o", lw=2, label="Число записей")
ax4b.grid(False); ax4b.set_ylabel("Число записей", color="#E63946")
ax4.set_xticks(x); ax4.set_xticklabels(by_cat.index, rotation=35, ha="right", fontsize=8)
ax4.set_ylabel("Средняя цена, руб.", color="#55A868")
ax4.set_title("4. Средняя цена и объём данных по категориям (Bar + Line)\n"
              "обоснование: категории не упорядочены, нужен bar, а не line", fontsize=10, fontweight="bold")
for b, v in zip(bars, by_cat["avg_price"]):
    ax4.text(b.get_x() + b.get_width() / 2, b.get_height(), f"{v:,.0f}",
             ha="center", va="bottom", fontsize=7.5)
h1, l1 = ax4.get_legend_handles_labels(); h2, l2 = ax4b.get_legend_handles_labels()
ax4.legend(h1 + h2, l1 + l2, fontsize=8, loc="upper right")

# График 5. Scatter: связь двух числовых переменных
sc = (df.groupby(["product_id", "category"]).agg(avg_price=("price", "mean")).reset_index()
        .merge(df_sup, on="product_id"))
r = sc["supplier_count"].corr(sc["avg_price"])
ax5.scatter(sc["supplier_count"], sc["avg_price"], c="#4C72B0", alpha=0.65,
            s=40, edgecolor="white")
ax5.text(0.05, 0.95, f"r = {r:.2f}\nn = {len(sc)}", transform=ax5.transAxes, va="top", fontsize=9,
         bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#DEE2E6"))
ax5.set_xlabel("Число поставщиков"); ax5.set_ylabel("Средняя цена товара, руб.")
ax5.set_title("5. Поставщики и цена (Scatter)\nобоснование: связь двух числовых переменных", fontsize=10, fontweight="bold")

fig.text(0.5, 0.005,
         f"Среднее = {mean_p:,.0f} руб. | медиана = {median_p:,.0f} руб. | "
         f"SD = {std_p:,.0f} руб. | IQR = {iqr:,.0f} руб. | выбросов: {len(outliers)}",
         ha="center", fontsize=9.5,
         bbox=dict(boxstyle="round,pad=0.4", fc="#FFF3CD", ec="#FFC107"))

out_png = os.path.join(OUT_DIR, "data_analysis.png")
fig.savefig(out_png, dpi=150, bbox_inches="tight")
print("\nГрафик сохранён:", out_png)

# ---------- 5. Выводы и аномалии ----------
print("\n=== Выводы по графикам ===")
skew = "правосторонний скос" if mean_p > median_p else "левосторонний скос"
print(f"1. Histogram: среднее {mean_p:,.0f} и медиана {median_p:,.0f} расходятся, {skew}; "
      f"большинство цен сосредоточено в нижней части диапазона.")
print(f"2. Boxplot: дороже остальных '{by_cat.index[0]}' "
      f"(средняя {by_cat['avg_price'].iloc[0]:,.0f} руб.), "
      f"дешевле '{by_cat.index[-1]}' ({by_cat['avg_price'].iloc[-1]:,.0f} руб.).")
print(f"3. ECDF: 25% записей дешевле {q1:,.0f} руб., 75% дешевле {q3:,.0f} руб.")
print(f"4. Bar: число записей по категориям одинаково ({by_cat['records'].unique()}), "
      f"поэтому разница средних не объясняется объёмом выборки.")
print(f"5. Scatter: r = {r:.2f}, "
      + ("связь слабая, число поставщиков не определяет цену." if abs(r) < 0.4
         else "связь заметная, требует проверки регрессией."))

bad = df_check[(df_check["prices_cnt"] < 2) | (df_check["sup_cnt"] < 1)]
print("\n=== Аномалии ===")
print(f"Выбросы по 1.5 x IQR: {len(outliers)}")
if len(outliers):
    print(outliers.sort_values("price", ascending=False)[["product_name", "category", "price"]]
          .head(10).to_string(index=False))
print(f"Товары с <2 ценами или без поставщика: {len(bad)}")
if len(bad):
    print(bad.to_string(index=False))
else:
    print("Нарушений целостности не обнаружено: у всех товаров >=2 цен и >=1 поставщика.")
