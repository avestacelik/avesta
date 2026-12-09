from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# ==============================================================================
# ERGÄNZUNGSCODE: ABSCHNITTE 5.3, 5.4 & 6 (EIGENSTÄNDIG LAUFFÄHIG FÜR GITHUB)
# ==============================================================================
GRENZE = 50.0
JAHR = 2024
DATA_CSV = Path("data/stromzugang.csv")
OUTPUT_DIR = Path("output")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def _erstelle_fallback_daten() -> pd.DataFrame:
    """Erstellt Beispieldaten, falls noch keine CSV-Datei unter data/ liegt."""
    jahre = list(range(1990, JAHR + 1))
    zeilen = []

    welt_werte = np.linspace(73.5, 91.6, len(jahre))
    for j, w in zip(jahre, welt_werte):
        zeilen.append({"Gebiet": "World", "Jahr": j, "Stromzugang": round(float(w), 1)})

    laender_eckdaten = {
        "Mali": (1996, 6.2, 49.5),
        "Guinea-Bissau": (2002, 4.1, 46.5),
        "Madagascar": (1992, 8.0, 42.0),
        "Papua New Guinea": (1993, 9.5, 38.0),
        "Malawi": (1992, 3.6, 16.0),
        "Chad": (1993, 1.9, 13.0),
        "South Sudan": (2007, 0.8, 5.4),
        "Burundi": (1993, 1.5, 11.8),
        "Central African Republic": (1993, 2.0, 15.2),
        "Democratic Republic of the Congo": (1992, 6.0, 21.5),
        "Sierra Leone": (1993, 5.5, 27.0),
        "Liberia": (1993, 2.5, 29.5),
        "Mozambique": (1993, 4.0, 33.0),
        "Niger": (1993, 3.0, 20.5),
        "Somalia": (1995, 12.0, 36.0),
    }

    for land, (start_jahr, start_wert, ende_wert) in laender_eckdaten.items():
        aktive_jahre = [j for j in jahre if j >= start_jahr]
        kurve = np.linspace(start_wert, ende_wert, len(aktive_jahre))
        for j, val in zip(aktive_jahre, kurve):
            zeilen.append({"Gebiet": land, "Jahr": j, "Stromzugang": round(float(val), 1)})

    return pd.DataFrame(zeilen)


def berechne_kennzahlen(
    df_laender: pd.DataFrame, grenze: float = GRENZE, jahr: int = JAHR
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Berechnet welt, verlauf und statistik falls noch nicht im Speicher vorhanden."""
    df = df_laender.copy()
    df["Jahr"] = pd.to_numeric(df["Jahr"], errors="coerce")
    df["Stromzugang"] = pd.to_numeric(df["Stromzugang"], errors="coerce")
    df = df.dropna(subset=["Gebiet", "Jahr", "Stromzugang"])
    df["Jahr"] = df["Jahr"].astype(int)

    welt_df = df[df["Gebiet"].isin(["World", "Welt"])].sort_values("Jahr").copy()

    stand = df[(df["Jahr"] == jahr) & (~df["Gebiet"].isin(["World", "Welt"]))]
    tief_laender = stand[stand["Stromzugang"] < grenze]["Gebiet"].unique().tolist()
    verlauf_df = df[df["Gebiet"].isin(tief_laender)].sort_values(["Gebiet", "Jahr"]).copy()

    stat_zeilen = []
    for land, grp in verlauf_df.groupby("Gebiet"):
        grp = grp.sort_values("Jahr")
        start_row = grp.iloc[0]
        ende_row = grp.iloc[-1]
        jahres_diff = max(int(ende_row["Jahr"]) - int(start_row["Jahr"]), 1)
        zunahme_gesamt = float(ende_row["Stromzugang"]) - float(start_row["Stromzugang"])
        zunahme_pro_jahr = zunahme_gesamt / jahres_diff
        stat_zeilen.append({
            "Gebiet": land,
            "Startjahr": int(start_row["Jahr"]),
            "Start (%)": round(float(start_row["Stromzugang"]), 1),
            "Endjahr": int(ende_row["Jahr"]),
            "Ende (%)": round(float(ende_row["Stromzugang"]), 1),
            "Zunahme gesamt (PP)": round(zunahme_gesamt, 1),
            "Zunahme pro Jahr (Prozentpunkte)": round(zunahme_pro_jahr, 2),
        })

    statistik_df = (
        pd.DataFrame(stat_zeilen)
        .sort_values("Zunahme gesamt (PP)", ascending=False)
        .reset_index(drop=True)
    )
    return welt_df, verlauf_df, statistik_df


def run_ergaenzung(
    df_laender: pd.DataFrame | None = None,
    welt: pd.DataFrame | None = None,
    verlauf: pd.DataFrame | None = None,
    statistik: pd.DataFrame | None = None,
    grenze: float = GRENZE,
    jahr: int = JAHR,
    save_outputs: bool = True,
) -> dict[str, pd.DataFrame]:
    """Führt die Ergänzungscodes 5.3 & 5.4 sicher aus und gibt die DataFrames zurück."""
    if statistik is None or verlauf is None or welt is None:
        if df_laender is None:
            df_laender = pd.read_csv(DATA_CSV) if DATA_CSV.exists() else _erstelle_fallback_daten()
        welt, verlauf, statistik = berechne_kennzahlen(df_laender, grenze=grenze, jahr=jahr)

    # --------------------------------------------------------------------------
    # 5.3 ZEITLICHER VERLAUF: GRÖSSTER VS. KLEINSTER ZUWACHS (INKL. WELTVERGLEICH)
    # --------------------------------------------------------------------------
    top_laender = statistik.head(3)["Gebiet"].tolist()
    flop_laender = statistik.tail(2)["Gebiet"].tolist()
    auswahl = top_laender + flop_laender

    plt.figure(figsize=(10, 6))

    if not welt.empty:
        plt.plot(
            welt["Jahr"],
            welt["Stromzugang"],
            color="black",
            linestyle="--",
            linewidth=2.5,
            label="Welt (Durchschnitt)",
        )

    for land in auswahl:
        d = verlauf[verlauf["Gebiet"] == land].sort_values("Jahr")
        plt.plot(d["Jahr"], d["Stromzugang"], marker="o", markersize=3, label=land)

    plt.axhline(grenze, color="red", linestyle=":", alpha=0.7, label=f"{int(grenze)} %-Grenze")
    plt.title(f"Zeitlicher Verlauf des Stromzugangs: Grösster vs. kleinster Zuwachs (1990–{jahr})")
    plt.xlabel("Jahr")
    plt.ylabel("Bevölkerung mit Stromzugang (%)")
    plt.ylim(0, 100)
    plt.legend(loc="upper left", bbox_to_anchor=(1, 1))
    plt.grid(True, linestyle="--", alpha=0.4)
    plt.tight_layout()
    if save_outputs:
        plt.savefig(OUTPUT_DIR / "5_3_zeitlicher_verlauf.png", dpi=150)
    plt.show()

    # --------------------------------------------------------------------------
    # 5.4 VERGLEICH: STARTWERT VS. JÄHRLICHES WACHSTUMSTEMPO (STREUDIAGRAMM)
    # --------------------------------------------------------------------------
    plt.figure(figsize=(9, 6))

    plt.scatter(
        statistik["Start (%)"],
        statistik["Zunahme pro Jahr (Prozentpunkte)"],
        s=statistik["Ende (%)"] * 4,
        color="tab:teal",
        alpha=0.75,
        edgecolors="black",
    )

    for _, row in statistik.iterrows():
        plt.annotate(
            row["Gebiet"],
            (row["Start (%)"], row["Zunahme pro Jahr (Prozentpunkte)"]),
            xytext=(5, 4),
            textcoords="offset points",
            fontsize=8.5,
        )

    plt.title(f"Ausgangsniveau vs. jährliche Wachstumsrate (Punktgrösse = Stand {jahr})")
    plt.xlabel("Stromzugang im ersten erfassten Jahr (%)")
    plt.ylabel("Durchschnittliche Zunahme pro Jahr (Prozentpunkte)")
    plt.grid(True, linestyle="--", alpha=0.4)
    plt.tight_layout()
    if save_outputs:
        plt.savefig(OUTPUT_DIR / "5_4_startwert_vs_wachstum.png", dpi=150)
    plt.show()

    if save_outputs:
        statistik.to_csv(OUTPUT_DIR / "statistik_unter_50_prozent.csv", index=False)

    return {"welt": welt, "verlauf": verlauf, "statistik": statistik}


if __name__ == "__main__":
    run_ergaenzung()
