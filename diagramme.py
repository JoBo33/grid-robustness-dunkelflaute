import matplotlib.pyplot as plt
import pandas as pd
from pathlib import Path
import numpy as np
import networkx as nx
from adjustText import adjust_text
import netz

ABB_PFAD = Path(__file__).resolve().parent / "Ergebnisse"/"Abbildungen"
ABB_PFAD.mkdir(parents=True, exist_ok=True)

def zeichne_ausfallanzahl_bei_U(df):
    """
    Zeichnet die Anzahl und den relativen Anteil der Ausfälle 
    mit Überlastung für Netz- und Generatortransformatorausfälle.

    Parameter:
    df : pandas.DataFrame
        Ergebnistabelle mit mindestens den Spalten "alpha", "menge" und "U".

    Rückgabe: void
        Speichert die Abbildung der Ausfallanzahlen.
    """
    anzahl = df[df.U > 0].groupby(["alpha","menge"]).size().unstack(fill_value=0)
    anzahl = anzahl.reindex(sorted(df["alpha"].unique()), fill_value=0)
    anzahl_leitungen = df[df.alpha == 0.0].groupby("menge").size()
    fig, ax = plt.subplots(1,2,figsize=(15,7))
    ax[0].plot(anzahl.index, anzahl["GT"], label="Ausfälle Generatortransformatoren", linestyle = "--")
    ax[0].plot(anzahl.index, anzahl["Netz"], label="Ausfälle im Netz")
    ax[0].set_xlabel("Dunkelflautenfaktor α")
    ax[0].set_ylabel("Ausfälle mit Überlastung")
    ax[0].legend(frameon=False, loc="upper right", fontsize=15)
    ax[1].plot(anzahl.index, anzahl["GT"]/anzahl_leitungen.get("GT"), label="rel. Ausfälle Generatortransformatoren", linestyle = "--")
    ax[1].plot(anzahl.index, anzahl["Netz"]/anzahl_leitungen.get("Netz"), label="rel. Ausfälle im Netz")
    ax[1].set_xlabel("Dunkelflautenfaktor α")
    ax[1].set_ylabel("relative Ausfälle mit Überlastung")
    ax[1].legend(frameon=False, loc="upper right", fontsize=15)

    fig.tight_layout()
    fig.savefig(ABB_PFAD / "abb_anzahl_kritischer_ausfälle.pdf")


def zeichne_schlimmsten_ausfall(df):
    """
    Zeichnet für jeden Dunkelflautenfaktor die höchste Überlastung eine Netzausfalls.

    Parameter:
    df : panda-DataFrame
        Ergebnistabelle mit mindestens den Spalten "alpha", "menge" und "U".

    Rückgabe: void
        Speichert die Abbildung der schlimmsten Netzausfälle.
    """
    df_s = df[df["menge"] == "Netz"]
    idx = df_s.groupby("alpha")["U"].idxmax()
    schlimmste = df_s.loc[idx].sort_values("alpha")

    fig, ax = plt.subplots(figsize=(15,7))
    ax.plot(schlimmste["alpha"], schlimmste["U"])
    ax.set_xlabel("Dunkelflautenfaktor α")
    ax.set_ylabel("relative Überlastung des schlimmsten Ausfalls")
    fig.tight_layout()
    fig.savefig(ABB_PFAD / "abb_schlimmste_ausfälle.pdf")

def zeichne_ueberlastung(df):
    """
    Zeichnet mittlere und maximale Überlastungen für den Grundfall, 
    Netzausfälle und Generatortransformatorausfälle.

    Parameter:
    df : pandas.DataFrame
        Ergebnistabelle mit mindestens den Spalten "Ausfall", "alpha", "menge" und "U".

    Rückgabe: void
        Speichert die Abbildung der Überlastung. 
    """
    ohne_ausfall = df[df["Ausfall"] == "kein"]
    netzausfall = df[df["menge"] == "Netz"]
    gtausfall = df[df["menge"] == "GT"]
    ohne_ausfall_werte = ohne_ausfall.groupby("alpha")["U"].agg(["mean", "max"])
    netzausfall_werte = netzausfall.groupby("alpha")["U"].agg(["mean", "max"])
    gtausfall_werte = gtausfall.groupby("alpha")["U"].agg(["mean", "max"])
    
    fig, ax = plt.subplots(2,1,figsize=(12,15))
    ax[0].plot(ohne_ausfall_werte.index, ohne_ausfall_werte["mean"], label="ohne Ausfall, Druchschnitt/Maximum")
    #ax.plot(ohne_ausfall_werte.index, ohne_ausfall_werte["max"], label="ohne Ausfall, Maximum") # dasselbe wie mean (=0 überall)
    ax[0].plot(netzausfall_werte.index, netzausfall_werte["mean"], label="Leitungsausfall, Druchschnitt",linestyle="--")
    ax[0].plot(netzausfall_werte.index, netzausfall_werte["max"], label="Leitungsausfall, Maximum", linestyle=":")
    ax[0].set_xlabel("Dunkelflautenfaktor α")
    ax[0].set_ylabel("U(e)")
    ax[0].legend(frameon=False)
    
    ax[1].plot(ohne_ausfall_werte.index, ohne_ausfall_werte["mean"], label="ohne Ausfall, Druchschnitt/Maximum")
    ax[1].plot(gtausfall_werte.index, gtausfall_werte["mean"], label="Generatortransformatorausfall, Druchschnitt", linestyle="--")
    ax[1].plot(gtausfall_werte.index, gtausfall_werte["max"], label="Generatortransformatorausfall, Maximum", linestyle=":")
    ax[1].set_xlabel("Dunkelflautenfaktor α")
    ax[1].set_ylabel("U(e)")
    ax[1].legend(frameon=False)
    fig.tight_layout()
    fig.savefig(ABB_PFAD / "abb_ueberlastung.pdf")

def zeichne_vergleich_topologisch_kritisch_mit_uberlastung(df_a, df_u, alpha):
    """
    Vergleicht die Änderung der algebraischen Konnektivität 
    mit der Überlastung bei Netzausfällen für einen Dunkelflautenfaktor.

    Punkte mit hoher Überlastung oder großer Änderung 
    der algebraischen Konnektivität werden zustätzlich beschriftet.

    Parameter:
    df_a : pandas.DataFrame
        Tabelle der Ausfälle mit mindestens den Spalten "Ausfall" und "Delta_a".
    df_u : pandas.DataFrame
        Ergebnistabelle mit mindestens den Spalten "alpha", "menge", "Ausfall" und "U".
    alpha : float
        Dunkelflautenfaktor, für den die Ausfälle verglichen werden. 

    Rückgabe: void
        Speichert die Vergleichsabbildung. 
    """
    d = df_u[df_u["alpha"] == alpha]
    d = d.merge(df_a[["Ausfall", "Delta_a"]], on="Ausfall")
    d = d[d["menge"] == "Netz"]
    fig, ax = plt.subplots(figsize=(10,7))
    ax.scatter(d["Delta_a"], d["U"], s=50)
    punkte_mit_besch = d[(d["U"] > 0.2) | (d["Delta_a"] > 0.4)]
    beschriftung = [ax.text(l["Delta_a"], l["U"], l["Ausfall"], fontsize=15) for _, l in punkte_mit_besch.iterrows()]
    adjust_text(beschriftung, ax = ax)
    ax.set_xlabel(r"$\Delta a(e)$")
    ax.set_ylim(-0.1,0.8)
    ax.set_xlim(-0.1,1.1)
    ax.set_ylabel("U(e)")
    fig.tight_layout()
    fig.savefig(ABB_PFAD / "abb_ueberlastung_algebraische_konnektivität.pdf")

def zeichne_nicht_gedeckte_last(df_L, df_a):
    """
    Zeichnet die mittlere und maximale nicht gedeckte Last für Ausfälle, 
    die das Netzwerk zerfallen lassen sowie für die übrigen Ausfälle.

    Parameter:
    df_L : pandas.DataFrame
        Ergebnistabelle mit mindestens den Spalten "Ausfall", "alpha" und "L_nd".
    df_a : pandas.DataFrame
        Tabelle der Ausfälle mindestens mit den Spalten "Ausfall" und "Delta_a".

    Rückgabe: void
        Speichert die Abbildung der nicht gedeckten Last.
    """
    zerfall_kanten = df_a.loc[df_a["Delta_a"].astype(int) == 1, "Ausfall"]

    ausfaelle = df_L[df_L["Ausfall"] != "kein"]
    ist_zerfall = ausfaelle["Ausfall"].isin(zerfall_kanten)

    ohne_zerfall = ausfaelle[~ist_zerfall].groupby("alpha")["L_nd"].agg(["mean", "max"])
    bruecken_und_gt = ausfaelle[ist_zerfall].groupby("alpha")["L_nd"].agg(["mean", "max"])
    print("L_nd durchschnitt\n", bruecken_und_gt["mean"])
    fig, ax = plt.subplots(figsize=(11,7))
    ax.plot(ohne_zerfall.index, ohne_zerfall["max"], label="ohne Zerfall, Druchschnitt/Maximum")
    ax.plot(bruecken_und_gt.index, bruecken_und_gt["mean"], label="Brücken-/Generatortransformatorausfall, Druchschnitt", linestyle="--")
    ax.plot(bruecken_und_gt.index, bruecken_und_gt["max"], label="Brücke-/Generatortransformatorausfall, Maximum", linestyle=":")
    ax.set_xlabel("Dunkelflautenfaktor α")
    ax.set_ylabel(r"$L^{\text{nd}}$ [in MW]")
    ax.legend(frameon=False, fontsize=15)
    fig.tight_layout()
    fig.savefig(ABB_PFAD / "abb_nicht_gedeckte_last.pdf")

def zeichne_netzplan(E,n,WS,SK,p_last,E_gt):
    """
    Zeichnet den Netzplan mit den Knotentypen sowie Generatortransformatoren und hervorgehobenen Brückenkanten.

    Parameter: 
    E : np.ndarray
        Matrix der Kanten des Netwerkes.
    n : int
        Anzahl der Knoten im Netzwerk.
    WS : np.ndarray
        Indizes der Knoten mit Wind- und Solarparks.
    SK : np.ndarray
        Indizes der Knoten mit steuerbaren Kraftwerken. 
    p_last : np.ndarray
        Vektor der Lasten an den Knoten.
    E_gt : np ndarray
        Indizes der Generatortransformatoren in E. 

    Rückgabe: void
        Speichert die Abbildung des Netzplans. 
    """

    G = nx.Graph()
    G.add_nodes_from(range(1, n + 1))
    kanten = list(zip(E[:,0].astype(int), E[:,1].astype(int)))
    G.add_edges_from(kanten)
    pos = nx.kamada_kawai_layout(G) # immer gleiches Ergebnis
    pos[24] = pos[24] + np.array([-0.1,-0.2]) #Überlappung vermeiden

    # Knotentypen
    ws  = WS + 1  # Knoten 30
    sk  = SK + 1  # 31..39
    last = [i + 1 for i in range(n) if p_last[i] > 0 and i + 1 not in sk]
    rest = [v for v in G.nodes if v not in ws and v not in sk and v not in last]  # Verbindungsknoten

    # Kanten: Generatortrafos gestrichelt, Brücken hervorgehoben
    gt      = [kanten[k] for k in E_gt]
    bruecken = [(16, 19), (19, 20)]
    normal  = [e for e in kanten if e not in gt and e not in bruecken]

    fig, ax = plt.subplots(figsize=(15/2.54, 12/2.54))
    nx.draw_networkx_edges(G, pos, edgelist=normal, width=1, edge_color="grey", ax=ax, label="Leitung")
    nx.draw_networkx_edges(G, pos, edgelist=gt, width=1, edge_color="grey", style="dashed", ax=ax, label="Generatortransformator")
    nx.draw_networkx_edges(G, pos, edgelist=bruecken, width=2.5, edge_color="darkgrey", ax=ax, label="Brücke")

    nx.draw_networkx_nodes(G, pos, nodelist=sk,   node_shape="s", node_color="blue", node_size=220, label="steuerbares Kraftwerk (SK)", ax=ax)
    nx.draw_networkx_nodes(G, pos, nodelist=ws,   node_shape="^", node_color="orange", node_size=260, label="Offshore-Windpark (WS)", ax=ax)
    nx.draw_networkx_nodes(G, pos, nodelist=last, node_shape="o", node_color="lightgrey", edgecolors="grey", node_size=180, label="Lastknoten", ax=ax)
    nx.draw_networkx_nodes(G, pos, nodelist=rest, node_shape="o", node_color="white",   edgecolors="grey", node_size=180, label="Verbindungsknoten", ax=ax)
    
    labels_sk = {node: str(node) for node in sk}
    nx.draw_networkx_labels(G, pos, font_size=7, ax=ax)
    nx.draw_networkx_labels(G, pos, font_size=7, labels=labels_sk, ax=ax, font_color="white")

    ax.legend(loc="upper left", frameon=False, fontsize=8, markerscale=0.7)
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(ABB_PFAD / "abb_netzplan.pdf")

def print_calculations(df_u_l,df_a):
    """
    Gibt ausgewählte Kennzahlen zu Überlastungen, Ausfällen, algebraischer Konnektivität und nicht gedeckter Last aus.

    Parameter:
    df_u_l : panda.DataFrame
        Ergebnistabelle mit mindestens den Spalten "alpha", "Ausfall", "menge", "U" und "L_nd".
    df_a : pandas.DataFrame
        Tabelle der Ausfälle mit mindestens den Spalten "Ausfall" und "Delta_a".

    Rückgabe: void
        Gibt die Kennzahlen in der Konsole aus. 
    """
    alphas = [0,0.06,0.2,0.45]
    print("Überlastung")
    ref = df_u_l[df_u_l["Ausfall"] == "kein"].set_index("alpha")
    print(ref.loc[alphas, ["gamma", "Reserve"]])
    print()

    ueber_netz = df_u_l[df_u_l["menge"] == "Netz"].groupby("alpha")["U"].agg(["mean","max"])
    ueber_gt = df_u_l[df_u_l["menge"] == "GT"].groupby("alpha")["U"].agg(["mean","max"])
    print("rel. Überlastung durch Netzausfall:\n",ueber_netz.loc[alphas])  
    print("rel. Überlastung durch GT-ausfall:\n",ueber_gt.loc[alphas])
    ueber_netz_count = df_u_l[(df_u_l["menge"] == "Netz") & (df_u_l["U"] > 0)].groupby("alpha").size()
    ueber_gt_count = df_u_l[(df_u_l["menge"] == "GT") & (df_u_l["U"] > 0)].groupby("alpha").size()
    print("Anzahl überlastung Netz",ueber_netz_count)
    print("Anzahl überlastung GT",ueber_gt_count)
    print("Mimmum der maximalen Überlatungen:", ueber_netz["max"].min())


    print()
    print("Delta a")
    bruecken = df_a[df_a["Delta_a"].astype(int) == 1]
    print(bruecken)
    print(bruecken.shape)
    print("3 kritischste Kanten: \n", df_a[df_a["Delta_a"] < 1]["Delta_a"].nlargest(3))
    print("3 irrelevantesten Kanten: \n", df_a["Delta_a"].nsmallest(3))

    print("\n nicht gedeckte Last\n")
    gt = df_u_l[df_u_l["menge"] == "GT"]
    gt_ausfaelle = (gt[gt["L_nd"] > 0].groupby("alpha").size().reindex(alphas, fill_value=0))
    gt_max= (gt.groupby("alpha")["L_nd"].max().reindex(alphas, fill_value=0))
    print("Ausfälle GT mit L_nd > 0: \n", gt_ausfaelle)
    print("Max Werte von L_nd bei GT: \n", gt_max)

    dunkelflaute = df_u_l[df_u_l["alpha"] == 0.06]
    idx_max_L = dunkelflaute["L_nd"].idxmax()
    print("max L_nd bei 0.06:", dunkelflaute.loc[idx_max_L,"L_nd"], dunkelflaute.loc[idx_max_L,"Ausfall"] )
    idx_max_U = dunkelflaute["U"].idxmax()
    print("max U bei 0.06:", dunkelflaute.loc[idx_max_U,"U"], dunkelflaute.loc[idx_max_U,"Ausfall"] )
    hohe_einspeisung = df_u_l[df_u_l["alpha"] == 0.45]
    idx_max_U = hohe_einspeisung["U"].idxmax()
    print("max U bei 0.45:", hohe_einspeisung.loc[idx_max_U,"U"], hohe_einspeisung.loc[idx_max_U,"Ausfall"] )



def main():
    """
    Lädt die Ergebnisdateien und gibt ausgewählte Kennzahlen aus.

    Rückgabe: void
    """
    plt.rcParams.update({
        "lines.linewidth": 6.0,
        "font.size": 20
    })
    df_a = pd.read_csv("./Ergebnisse/Ergebnisse_delta_a.csv", sep=';')
    df_U_L_nd = pd.read_csv("./Ergebnisse/Ergebnisse_U_und_L_nd.csv", sep=';')

    zeichne_ausfallanzahl_bei_U(df_U_L_nd)
    zeichne_schlimmsten_ausfall(df_U_L_nd)
    zeichne_netzplan(netz.E, netz.n, netz.WS, netz.SK, netz.p_last,netz.E_gt)
    zeichne_ueberlastung(df_U_L_nd)
    zeichne_vergleich_topologisch_kritisch_mit_uberlastung(df_a, df_U_L_nd, alpha=0.06)
    zeichne_nicht_gedeckte_last(df_U_L_nd, df_a)

    print_calculations(df_U_L_nd,df_a)

if __name__ == "__main__":
    main()
