import pandas as pd

df = pd.read_csv("share-of-the-population-with-access-to-electricity.csv")

# Lange Spaltennamen kürzen
df = df.rename(columns={"Share of the population with access to electricity": "Anteil"})

# Nur das Jahr 2024 und Länder mit weniger als 50 %
df2024 = df[df["Year"] == 2024]
tief = df2024[df2024["Anteil"] < 50].sort_values("Anteil")

print(tief)
# Gruppen wie "Low-income countries" entfernen (Code beginnt mit OWID)
df = df[df["Code"].notna()]
df = df[~df["Code"].str.startswith("OWID")]

# Nur das Jahr 2024 und Länder mit weniger als 50 %
df2024 = df[df["Year"] == 2024]
tief = df2024[df2024["Anteil"] < 50].sort_values("Anteil")

print(tief)
print("Anzahl Länder:", len(tief))
