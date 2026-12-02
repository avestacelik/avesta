import pandas as pd

df = pd.read_csv("share-of-the-population-with-access-to-electricity.csv")
value_col = "Share of the population with access to electricity"

# 1. Länder im Jahr 2024 mit < 50 % Stromzugang (ohne OWID_-Aggregate)
df_2024 = df[
    (df["Year"] == 2024)
    & (df[value_col] < 50)
    & (df["Code"].notna())
    & (~df["Code"].str.startswith("OWID_"))
].sort_values(value_col)

countries_2024 = df_2024["Entity"].tolist()

# 2. Pivot-Tabelle A: Länder als Zeilen, ausgewählte Jahre als Spalten
years_selected = [1992, 2000, 2007, 2015, 2020, 2024]
pivot_years = (
    df[df["Entity"].isin(countries_2024) & df["Year"].isin(years_selected)]
    .pivot_table(index="Entity", columns="Year", values=value_col, aggfunc="mean")
    .reindex(countries_2024)
    .round(1)
)
print("=== Pivot A: Stromzugang (%) nach Jahr ===")
print(pivot_years.to_string())

# 3. Pivot-Tabelle B: Kennzahlen als Zeilen, Länder als Spalten
rows = []
for country in countries_2024:
    sub = df[df["Entity"] == country].sort_values("Year")
    val_2024 = sub.loc[sub["Year"] == 2024, value_col].iloc[0]
    row_1990 = sub[sub["Year"] == 1990]
    if not row_1990.empty:
        start_year = 1990
        val_start = row_1990[value_col].iloc[0]
    else:
        first_row = sub.iloc[0]
        start_year = int(first_row["Year"])
        val_start = first_row[value_col]

    diff_pp = val_2024 - val_start
    avg_pp_per_year = diff_pp / (2024 - start_year)

    rows.append({
        "Entity": country,
        "Startjahr": start_year,
        "Start (%)": round(val_start, 1),
        "2024 (%)": round(val_2024, 1),
        "Gesamtänderung (PP)": round(diff_pp, 1),
        "Ø pro Jahr (PP/Jahr)": round(avg_pp_per_year, 2),
    })

metrics_df = pd.DataFrame(rows).set_index("Entity")
pivot_countries = metrics_df.T
print("\n=== Pivot B: Kennzahlen transponiert (Länder als Spalten) ===")
print(pivot_countries.to_string())
