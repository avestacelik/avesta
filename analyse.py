import pandas as pd

df = pd.read_csv("share-of-the-population-with-access-to-electricity.csv")

# Lange Spaltennamen kürzen
df = df.rename(columns={"Share of the population with access to electricity": "Anteil"})

# Gruppen wie "Low-income countries" entfernen (Code beginnt mit OWID)
df = df[df["Code"].notna()]
df = df[~df["Code"].str.startswith("OWID")]

# Nur das Jahr 2024 und Länder mit weniger als 50 %
df2024 = df[df["Year"] == 2024]
tief = df2024[df2024["Anteil"] < 50].sort_values("Anteil")

print(tief)
print("Anzahl Länder:", len(tief))
# %% Daten laden und aufbereiten
import math
import pandas as pd
import matplotlib.pyplot as plt

pd.set_option('display.max_columns', None)   # Tabellen komplett anzeigen
pd.set_option('display.width', 200)

daten = pd.read_csv('share-of-the-population-with-access-to-electricity.csv', skiprows=1,
                    names=['Gebiet', 'Code', 'Jahr', 'Stromzugang'])

# Gruppen (z. B. "Low-income countries", "World") entfernen: nur echte Länder behalten
ist_gruppe = daten['Code'].isna() | daten['Code'].str.startswith('OWID', na=False)
daten = daten[~ist_gruppe]

print('Anzahl Länder:', daten['Gebiet'].nunique())
print('Daten von', daten['Jahr'].min(), 'bis', daten['Jahr'].max())

# %% Länder mit weniger als 50 % Stromzugang im Jahr 2024
GRENZE = 50
JAHR = 2024

d2024 = daten[daten['Jahr'] == JAHR]
tief = d2024[d2024['Stromzugang'] < GRENZE].sort_values('Stromzugang')
laender = tief['Gebiet'].tolist()
verlauf = daten[daten['Gebiet'].isin(laender)].sort_values('Jahr')

print('Anzahl Länder unter', GRENZE, '%:', len(laender))
print(tief[['Gebiet', 'Stromzugang']].to_string(index=False))

# %% Entwicklung pro Land (Tabelle)
start = verlauf.groupby('Gebiet').first()   # erster verfügbarer Wert pro Land
ende = tief.set_index('Gebiet')

statistik = pd.DataFrame({
    'Startjahr': start['Jahr'],
    'Start (%)': start['Stromzugang'].round(1),
    'Ende (%)': ende['Stromzugang'].round(1),
})
statistik['Zunahme (Prozentpunkte)'] = (statistik['Ende (%)'] - statistik['Start (%)']).round(1)
statistik = statistik.sort_values('Zunahme (Prozentpunkte)', ascending=False)
print(statistik)

# %% Diagramm 1: Vergleich erstes verfügbares Jahr und 2024
fig, ax = plt.subplots(figsize=(9, 7))
for i, land in enumerate(laender):
    v1 = start.loc[land, 'Stromzugang']
    v2 = ende.loc[land, 'Stromzugang']
    ax.plot([v1, v2], [i, i], color='grey', zorder=1)
    ax.scatter(v1, i, color='tab:orange', s=60, zorder=2,
               label='Erstes verfügbares Jahr (in Klammer)' if i == 0 else None)
    ax.scatter(v2, i, color='tab:blue', s=60, zorder=2,
               label=str(JAHR) if i == 0 else None)

labels = [land + ' (' + str(int(start.loc[land, 'Jahr'])) + ')' for land in laender]
ax.set_yticks(range(len(laender)))
ax.set_yticklabels(labels)
ax.axvline(GRENZE, color='red', linestyle='--', label=str(GRENZE) + ' %-Grenze')
ax.set_xlim(0, 100)
ax.set_xlabel('Bevölkerung mit Stromzugang (%)')
ax.set_title('Stromzugang: erstes verfügbares Jahr und 2024 im Vergleich')
ax.grid(axis='x', alpha=0.3)
ax.legend(loc='lower right')
plt.tight_layout()
# plt.savefig('vergleich.png', dpi=150)   # # entfernen, um das Bild zu speichern
plt.show()

# %% Diagramm 2: Entwicklung pro Land
spalten = 5
zeilen = math.ceil(len(laender) / spalten)
fig, axes = plt.subplots(zeilen, spalten, figsize=(16, 3 * zeilen),
                         sharex=True, sharey=True, squeeze=False)
achsen = axes.flatten()
for ax, land in zip(achsen, laender):
    d = verlauf[verlauf['Gebiet'] == land]
    ax.plot(d['Jahr'], d['Stromzugang'], color='tab:blue')
    ax.axhline(GRENZE, color='red', linestyle='--', linewidth=0.8)
    ax.set_title(land, fontsize=9)
    ax.set_ylim(0, 100)
    ax.grid(alpha=0.3)
for ax in achsen[len(laender):]:
    ax.axis('off')
fig.suptitle('Entwicklung des Stromzugangs (rote Linie: 50 %)')
fig.supxlabel('Jahr')
fig.supylabel('Bevölkerung mit Stromzugang (%)')
plt.tight_layout()
# plt.savefig('entwicklung.png', dpi=150)
plt.show()