from pypower.case39 import case39
import numpy as np

net = case39() #Testnetz laden
V = net["bus"] #Knoten
gen = net["gen"] #Kraftwerke
E = net["branch"] #Leitungen und Transformatoren
n = V.shape[0] #Anzahl der Knoten

WS = np.array([29]) #Modellannahme: Offshore-Windpark bei Knoten 30 (Index 29)
p_il = np.zeros(n) #Initialisierung der installierten Erzteugungskapazität
p_il[WS] = net["gen"][1, 8] #p_i^installiert != 0 für Offshore-Windpark, sonst 0
SK = np.array([30, 31, 32, 33, 34, 35, 36, 37, 38]) #steuerbare Kraftwerke sind die Knoten 31-39 (Index 30-38)
p_last = net["bus"][:, 2] # p_i^Last
p_max = np.zeros(n) # Initialisierung der maximalen Erzeugungskapazizät
p_max[SK] = net["gen"][1:, 8] # p_i^max != 0 für steuerbare Kraftwerke, sonst 0
p_g = np.zeros(n) # Initialisierung der Erzeugungskapazizät
p_g[WS] = net["gen"][0, 1] # p_g != 0 für Offshore-Windpark, sonst 0
p_g[SK] = net["gen"][1:, 1] # p_g != 0 für steuerbare Kraftwerke, sonst 0
p_ref = np.minimum(p_g, p_max) # Referenzwerte für die Lastflussberechnung
SLACK_STANDARD = 30 # Knoten 31 als Slack-Knoten siehe Abschnitt 3.4


b = 1 / net["branch"][:, 3] # Suszeptanz der Leitungen und Transformatoren
f_max = net["branch"][:, 5] # Maximale Leitungslast
ist_trafo = net["branch"][:, 8] != 0 # Transformatoren identifizieren
E_gt = np.array([i for i in range(E.shape[0]) if E[i,8] >= 1 and (E[i, 1]-1 in SK or E[i, 1]-1  in WS)]) # Generatortransformatoren im Netz
E_netz = np.array([i for i in range(E.shape[0]) if i not in E_gt]) # Leitungen, die nicht zu Kraftwerken führen (außer Knoten 31)
xi = 0.83 # siehe Abschnitt 3.5


if __name__ == "__main__":
    print("Knoten:", V.shape[0])
    print("Generatoren:", gen.shape[0])
    print("Zweige:", E.shape[0])
    print("Lasten:", p_last.shape[0])
    print("Gesamte Bruttolast:", sum(p_last))
    print("Gesamte installierte Leistung:", sum(p_max))
    print("Transformatoren:", ist_trafo.sum())
    print(E[ist_trafo][:, [0, 1, 8]])
    print("E_netz", E_netz)
    print("E_gt", E_gt)
    print(E[4,1].astype(int) -1, WS)
    print(E[4,1].astype(int) -1 in WS)