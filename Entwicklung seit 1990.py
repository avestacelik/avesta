import pandas as pd

# 1. Daten laden
df = pd.read_csv("share-of-the-population-with-access-to-electricity.csv")
value_col = "Share of the population with access to electricity"

# 2. Länder im Jahr 2024 mit < 50 % Stromzugang filtern
# (OWID_-Codes sind regionale/Einkommens-Aggregate, keine einzelnen Länder)
df_2024 = df[
    (df["Year"] == 2024)
    & (df[value_col] < 50)
    & (df["Code"].notna())
    & (~df["Code"].str.startswith("OWID_"))
].sort_values(value_col)

countries_2024 = df_2024["Entity"].tolist()
print(f"Anzahl Länder mit < 50 % Stromzugang in 2024: {len(countries_2024)}\n")

# 3. Entwicklung seit 1990 (bzw. frühestem verfügbarem Jahr) bis 2024 berechnen
results = []

for country in countries_2024:
    sub = df[df["Entity"] == country].sort_values("Year")
    val_2024 = sub.loc[sub["Year"] == 2024, value_col].iloc[0]

    row_1990 = sub[sub["Year"] == 1990]
    if not row_1990.empty:
        start_year = 1990
        val_start = row_1990[value_col].iloc[0]
        basis = "1990"
    else:
        first_row = sub.iloc[0]
        start_year = int(first_row["Year"])
        val_start = first_row[value_col]
        basis = f"Frühester Wert ({start_year})"

    years_elapsed = 2024 - start_year
    diff_pp = val_2024 - val_start
    avg_pp_per_year = diff_pp / years_elapsed if years_elapsed > 0 else float("nan")

    results.append({
        "Land": country,
        "Code": sub["Code"].iloc[0],
        "Startjahr": start_year,
        "Basis": basis,
        "Start_%": round(val_start, 1),
        "2024_%": round(val_2024, 1),
        "Änderung_PP": round(diff_pp, 1),
        "Pro_Jahr_PP": round(avg_pp_per_year, 2),
    })

result_df = pd.DataFrame(results)
print(result_df.to_string(index=False))