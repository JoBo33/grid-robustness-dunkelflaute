import matplotlib.pyplot as plt
import pandas as pd
from pathlib import Path
import numpy as np
import networkx as nx
import netz

ABB_PFAD = Path(__file__).resolve().parent / "Ergebnisse"/"Abbildungen"
ABB_PFAD.mkdir(parents=True, exist_ok=True)

def zeichne_ausfallanzahl_bei_U(df):
    anzahl = df[df.U > 0].groupby(["alpha","menge"]).size().unstack(fill_value=0)

    anzahl_leitungen = df[df.alpha == 0.0].groupby("menge").size()
    fig, ax = plt.subplots(1,2,figsize=(15,7))
    ax[0].plot(anzahl.index, anzahl["Netz"], label="Ausfälle im Netz")
    ax[0].plot(anzahl.index, anzahl["GT"], label="Ausfälle Generatortransformatoren")
    ax[0].set_xlabel("Dunkelflautenfaktor α")
    ax[0].set_title("Anzahl kritischer Ausfälle")
    ax[0].set_ylabel("Ausfälle mit Überlastung")
    ax[0].legend(frameon=False)
    ax[1].plot(anzahl.index, anzahl["Netz"]/anzahl_leitungen.get("Netz"), label="relative Ausfälle im Netz")
    ax[1].plot(anzahl.index, anzahl["GT"]/anzahl_leitungen.get("GT"), label="relative Ausfälle Generatortransformatoren")
    ax[1].set_xlabel("Dunkelflautenfaktor α")
    ax[1].set_title("relative Anzahl kritischer Ausfälle")
    ax[1].set_ylabel("relative Ausfälle mit Überlastung")
    ax[1].legend(frameon=False)
    fig.tight_layout()
    fig.savefig(ABB_PFAD / "abb_anzahl_kritischer_ausfälle.pdf")


def zeichne_schlimmsten_ausfall(df):
    df_s = df[df["menge"] == "Netz"]
    idx = df_s.groupby("alpha")["U"].idxmax()
    schlimmste = df_s.loc[idx].sort_values("alpha")
    print(schlimmste)

    fig, ax = plt.subplots(figsize=(15,7))
    ax.plot(schlimmste["alpha"], schlimmste["U"])
    ax.set_xlabel("Dunkelflautenfaktor α")
    ax.set_title("Verlauf der höchsten Überlastung je alpha (relativ)")
    ax.set_ylabel("relative Überlastung des schlimmsten Ausfalls")
    fig.tight_layout()
    fig.savefig(ABB_PFAD / "abb_schlimmste_ausfälle.pdf")

def zeichne_netzplan(E,n,WS,SK,p_last,E_gt):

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
    nx.draw_networkx_edges(G, pos, edgelist=normal, width=1, edge_color="grey", ax=ax)
    nx.draw_networkx_edges(G, pos, edgelist=gt, width=1, edge_color="grey", style="dashed", ax=ax)
    nx.draw_networkx_edges(G, pos, edgelist=bruecken, width=2.5, edge_color="darkgrey", ax=ax)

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

def main():
    plt.rcParams.update({
        #TODO gucken, ob ichs brauche
    })
    df_a = pd.read_csv("./Ergebnisse/Ergebnisse_delta_a.csv", sep=';')
    df_U_L_nd = pd.read_csv("./Ergebnisse/Ergebnisse_U_und_L_nd.csv", sep=';')

    #zeichne_ausfallanzahl_bei_U(df_U_L_nd)
    #zeichne_schlimmsten_ausfall(df_U_L_nd)
    zeichne_netzplan(netz.E, netz.n, netz.WS, netz.SK, netz.p_last,netz.E_gt)

if __name__ == "__main__":
    main()
