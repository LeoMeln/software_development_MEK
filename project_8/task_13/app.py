# -*- coding: utf-8 -*-
"""task_8_13: Flask + PostgreSQL (student_task) + pandas + matplotlib."""

import io
import matplotlib
matplotlib.use("Agg")                      # сервер без GUI, только запись PNG
import matplotlib.pyplot as plt
import pandas as pd
from flask import Flask, jsonify, render_template, send_file
from sqlalchemy import create_engine, text

DB_URL = "postgresql+psycopg2://student:student@localhost:5432/student_task"
ENGINE = create_engine(DB_URL, pool_pre_ping=True)   # pandas 2.x работает через SQLAlchemy

app = Flask(__name__)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.alpha": 0.3})

SQL_PRICES = """
    SELECT p.id AS product_id, p.name AS product_name, p.category, pr.price
    FROM prices pr
    JOIN products p ON pr.product_id = p.id
"""


def load_prices():
    """Один источник данных для всех кнопок: числа и графики считаются по одному df."""
    with ENGINE.connect() as conn:
        df = pd.read_sql(text(SQL_PRICES), conn)
    df["price"] = df["price"].astype(float)          # NUMERIC приходит как Decimal
    return df


# Имена метрик нейтральные: total вместо count, чтобы не блокировал адблокер
METRICS = {
    "mean":   ("Средняя цена",            lambda s: s.mean()),
    "median": ("Медианная цена",          lambda s: s.median()),
    "std":    ("Стандартное отклонение",  lambda s: s.std()),   # ddof=1
    "total":  ("Количество записей о ценах", lambda s: float(s.size)),
}
UNITS = {"total": "записей"}


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/test")
def api_test():
    try:
        return jsonify({"ok": True, "rows": int(len(load_prices()))})
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500


@app.route("/api/metric/<name>")
def api_metric(name):
    if name not in METRICS:
        return jsonify({"error": f"Неизвестная метрика: {name}"}), 404
    try:
        s = load_prices()["price"]
        label, fn = METRICS[name]
        return jsonify({"label": label,
                        "value": round(float(fn(s)), 2),
                        "unit": UNITS.get(name, "руб.")})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


def fig_hist(df):
    """Histogram: линии среднего и медианы совпадают с кнопками mean и median."""
    s = df["price"]
    mean_v, median_v = s.mean(), s.median()
    fig, ax = plt.subplots(figsize=(9, 5.5))
    ax.hist(s, bins=20, color="#2A9D8F", edgecolor="white", alpha=0.9)
    ax.axvline(mean_v, color="#E63946", lw=2, ls="--", label=f"Среднее = {mean_v:,.2f} руб.")
    ax.axvline(median_v, color="#1A1A2E", lw=2, ls="-.", label=f"Медиана = {median_v:,.2f} руб.")
    ax.set_xlabel("Цена, руб.")
    ax.set_ylabel("Количество записей")
    ax.set_title("Распределение цен (histogram)")
    ax.legend(fontsize=9)
    ax.text(0.98, 0.97, f"n = {len(s)}\nSD = {s.std():,.2f} руб.",
            transform=ax.transAxes, ha="right", va="top", fontsize=9,
            bbox=dict(boxstyle="round,pad=0.35", fc="white", ec="#DEE2E6"))
    return fig


def fig_bar(df):
    """Bar: средняя цена по категориям. Линия названа отдельно, это другая агрегация."""
    by_cat = df.groupby("category")["price"].agg(["mean", "size"]).sort_values("mean", ascending=False)
    mean_of_means = by_cat["mean"].mean()
    fig, ax = plt.subplots(figsize=(10, 5.5))
    bars = ax.bar(range(len(by_cat)), by_cat["mean"], color="#4C72B0", edgecolor="white", width=0.6)
    ax.axhline(mean_of_means, color="#E63946", lw=2, ls="--",
               label=f"Среднее по категориям = {mean_of_means:,.2f} руб.")
    ax.set_xticks(range(len(by_cat)))
    ax.set_xticklabels(by_cat.index, rotation=35, ha="right", fontsize=9)
    ax.set_ylabel("Средняя цена, руб.")
    ax.set_title("Средняя цена по категориям (bar)")
    for b, v in zip(bars, by_cat["mean"]):
        ax.text(b.get_x() + b.get_width() / 2, b.get_height(), f"{v:,.0f}",
                ha="center", va="bottom", fontsize=8)
    ax.legend(fontsize=9)
    # Группы равного объёма (по 20 записей), поэтому невзвешенное среднее
    # по категориям численно совпадает с общим средним из кнопки «Среднее».
    ax.text(0.98, 0.97, f"записей на категорию: {sorted(by_cat['size'].unique())}",
            transform=ax.transAxes, ha="right", va="top", fontsize=8,
            bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#DEE2E6"))
    return fig


CHARTS = {"hist": fig_hist, "bar": fig_bar}


@app.route("/api/chart/<kind>")
def api_chart(kind):
    if kind not in CHARTS:
        return jsonify({"error": f"Неизвестный график: {kind}"}), 404
    try:
        fig = CHARTS[kind](load_prices())
        buf = io.BytesIO()
        fig.savefig(buf, format="png", dpi=130, bbox_inches="tight")
        plt.close(fig)                      # иначе фигуры копятся в памяти
        buf.seek(0)
        return send_file(buf, mimetype="image/png")
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False, use_reloader=False)
