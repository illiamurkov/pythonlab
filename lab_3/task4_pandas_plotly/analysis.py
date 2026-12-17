from pathlib import Path
import pandas as pd
import plotly.express as px

BASE_DIR = Path(__file__).resolve().parent
CSV_PATH = BASE_DIR / "vgsales.csv"
TEMPLATE = "plotly_white"


def main() -> None:
    df = pd.read_csv(CSV_PATH)

    print("=== 1. Базовая информация и типы данных ===")
    print(f"Размер таблицы: {df.shape[0]} строк, {df.shape[1]} столбцов")
    print(df.dtypes)

    print("\n=== 2. Описательная статистика ===")
    print(df.describe(include="all").T[["count", "mean", "std", "min", "50%", "max", "unique", "top"]])

    print("\n=== 3. Пропуски и дубликаты ===")
    print("Пропусков до очистки:\n", df.isna().sum()[df.isna().sum() > 0])
    duplicates_count = df.duplicated().sum()
    print(f"Полных дубликатов: {duplicates_count}")
    df = df.drop_duplicates().copy()

    # Заполняем пропуски: числовые — медианой, категориальные — модой
    year_median = df["Year"].median()
    df["Year"] = df["Year"].fillna(year_median).astype(int)

    publisher_mode = df["Publisher"].mode()[0]
    df["Publisher"] = df["Publisher"].fillna(publisher_mode)

    print("Пропусков после очистки:", int(df.isna().sum().sum()))

    # Новый числовой столбец: доля продаж в Северной Америке от мировых (%)
    df["NA_Share_Pct"] = (df["NA_Sales"] / df["Global_Sales"].replace(0, pd.NA) * 100).fillna(0.0).round(2)

    numeric_cols = ["Year", "NA_Sales", "EU_Sales", "JP_Sales", "Other_Sales", "Global_Sales", "NA_Share_Pct"]
    print("\n=== 4. Матрица корреляции ===")
    corr_matrix = df[numeric_cols].corr(numeric_only=True).round(3)
    print(corr_matrix)

    print("\n=== 5. Группировка по жанрам (Genre) ===")
    genre_stats = (
        df.groupby("Genre", as_index=False)["Global_Sales"]
        .agg(count="count", mean="mean", median="median", total="sum")
        .sort_values("total", ascending=False)
    )
    print(genre_stats.round(3).to_string(index=False))

    print("\n=== 6. Сводная таблица: средние Global_Sales по жанрам и топ-платформам ===")
    top_platforms = df["Platform"].value_counts().head(6).index
    pivot_df = (
        df[df["Platform"].isin(top_platforms)]
        .pivot_table(
            index="Genre",
            columns="Platform",
            values="Global_Sales",
            aggfunc="mean",
            fill_value=0.0,
        )
        .round(3)
    )
    print(pivot_df.to_string())

    print("\n=== 7. Топ-5 игр с Global_Sales >= 10 млн после 2005 года ===")
    top5_filtered = (
        df[(df["Year"] > 2005) & (df["Global_Sales"] >= 10.0)]
        .sort_values("Global_Sales", ascending=False)
        .loc[:, ["Name", "Platform", "Year", "Genre", "Global_Sales", "NA_Share_Pct"]]
        .head(5)
    )
    print(top5_filtered.to_string(index=False))

    # --- Визуализации Plotly ---
    # 1. Столбчатая диаграмма по сводной таблице (топ-6 жанров по сумме средних продаж по платформам)
    pivot_long = pivot_df.reset_index().melt(id_vars="Genre", var_name="Platform", value_name="Mean_Global_Sales")
    top6_genres = genre_stats["Genre"].head(6).tolist()
    fig1 = px.bar(
        pivot_long[pivot_long["Genre"].isin(top6_genres)],
        x="Genre",
        y="Mean_Global_Sales",
        color="Platform",
        barmode="group",
        text_auto=".2f",
        template=TEMPLATE,
        title="Средние мировые продажи (млн копий) по топ-6 жанрам и платформам",
        labels={"Genre": "Жанр", "Mean_Global_Sales": "Средние продажи, млн", "Platform": "Платформа"},
    )
    fig1.write_html(BASE_DIR / "01_genre_platform_sales.html")

    # 2. Распределение метрики по категориям (box plot по топ-6 жанрам, с ограничением выбросов для наглядности)
    box_df = df[df["Genre"].isin(top6_genres) & (df["Global_Sales"] <= 5.0)]
    fig2 = px.box(
        box_df,
        x="Genre",
        y="Global_Sales",
        color="Genre",
        template=TEMPLATE,
        title="Распределение мировых продаж (до 5 млн) по топ-6 жанрам",
        labels={"Genre": "Жанр", "Global_Sales": "Мировые продажи, млн"},
    )
    fig2.update_layout(showlegend=False)
    fig2.write_html(BASE_DIR / "02_sales_by_genre_box.html")

    # 3. Динамика по времени (суммарные мировые продажи по годам 1980-2016)
    yearly_sales = (
        df[(df["Year"] >= 1980) & (df["Year"] <= 2016)]
        .groupby("Year", as_index=False)["Global_Sales"]
        .sum()
    )
    fig3 = px.line(
        yearly_sales,
        x="Year",
        y="Global_Sales",
        markers=True,
        template=TEMPLATE,
        title="Динамика мировых продаж видеоигр по годам (1980–2016)",
        labels={"Year": "Год релиза", "Global_Sales": "Суммарные мировые продажи, млн"},
    )
    fig3.write_html(BASE_DIR / "03_yearly_global_sales.html")

    # 4. Тепловая карта по сводной таблице (жанры x регионы)
    region_pivot = (
        df.groupby("Genre", as_index=True)[["NA_Sales", "EU_Sales", "JP_Sales", "Other_Sales"]]
        .mean()
        .round(3)
    )
    fig4 = px.imshow(
        region_pivot,
        text_auto=".2f",
        aspect="auto",
        template=TEMPLATE,
        color_continuous_scale="Blues",
        title="Тепловая карта средних продаж (млн копий) по жанрам и регионам",
        labels={"x": "Регион", "y": "Жанр", "color": "Средние продажи, млн"},
    )
    fig4.write_html(BASE_DIR / "04_sales_heatmap.html")

    print("\nГотово! Сохранены 4 HTML-графика в:", BASE_DIR)


if __name__ == "__main__":
    main()