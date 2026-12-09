# Länder mit grösster und kleinster Gesamtzunahme auswählen
top_laender = statistik.head(3)['Gebiet'].tolist()      # Mali, Guinea-Bissau, Madagascar
flop_laender = statistik.tail(2)['Gebiet'].tolist()     # Chad, South Sudan
auswahl = top_laender + flop_laender

plt.figure(figsize=(10, 6))

# Welt-Referenzlinie einzeichnen
plt.plot(welt['Jahr'], welt['Stromzugang'], color='black', linestyle='--', linewidth=2.5, label='Welt (Durchschnitt)')

# Verläufe der ausgewählten Länder plotten
for land in auswahl:
    d = verlauf[verlauf['Gebiet'] == land].sort_values('Jahr')
    plt.plot(d['Jahr'], d['Stromzugang'], marker='o', markersize=3, label=land)

plt.axhline(GRENZE, color='red', linestyle=':', alpha=0.7, label=f'{GRENZE} %-Grenze')
plt.title('Zeitlicher Verlauf des Stromzugangs: Grösster vs. kleinster Zuwachs (1990–2024)')
plt.xlabel('Jahr')
plt.ylabel('Bevölkerung mit Stromzugang (%)')
plt.ylim(0, 100)
plt.legend(loc='upper left', bbox_to_anchor=(1, 1))
plt.grid(True, linestyle='--', alpha=0.4)
plt.tight_layout()
plt.show()
