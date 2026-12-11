
# TODO 
# 
# immer eine kante ausfallen lassen und delta_a berechnen (da nicht abhängig von alpha)
# bei jedem Ausfall alpha von 0 bis 0.5 in 0.01 schritten durchlaufen lassen und die überlastung und nicht gedeckte Last berechnen
# Pro alpha wird auch der Referenzwert der der Überlastung und der nicht gedeckten Last berechnet
# E_netz und E_gt getrennt auswerten

import pandas as pd
import numpy as np
from scipy.sparse.csgraph import connected_components
import kennzahlen
import lastfluss
import leistungsausgleich as la
import netz 

delta_a_werte = []
delta_a_werte.append({"Ausfall": "kein", "Delta_a": 0}) # ohne Ausfall
ref_lambda_2 = kennzahlen.berechne_ref_lambda_2(netz.E, netz.n) 
for i in range(netz.E.shape[0]):
    E_ausfall = np.delete(netz.E, i, axis=0)  
    delta_a = kennzahlen.berechne_delta_a(E_ausfall, netz.n, ref_lambda_2)  
    delta_a_werte.append({"Ausfall": f"Kante {netz.E[i,0].astype(int)} - {netz.E[i,1].astype(int)}", "Delta_a": round(float(delta_a), 4)})

df_da = pd.DataFrame(delta_a_werte)
df_da.to_csv("Ergebnisse/Ergebnisse_delta_a.csv", index=False, sep=';')


ergebnisse = []
schrittweite = 0.01
alpha_werte = np.arange(0, 0.51, schrittweite)
for alpha in  alpha_werte:
    #Berechnung Grundfall
    f, bilanz, gamma = lastfluss.berechne_dc_lastfluss_komplett(netz.p_last, netz.xi, alpha, netz.p_il, netz.p_max, netz.p_ref, netz.WS, netz.SK, netz.b, netz.E, netz.SLACK_STANDARD)
    U = kennzahlen.berechne_ueberlastung(f,netz.f_max)
    L_nd = kennzahlen.berechne_nicht_gedeckte_last([bilanz])
    ergebnisse.append({"alpha": alpha, "Ausfall": "kein", "menge": "Gesamt", "U": round(float(U), 4), 
                       "L_nd": round(float(L_nd), 4), "gamma": round(float(gamma)), "Reserve": round(float(-bilanz))})
    #Berechnung mit Ausfall
    for i, e in enumerate(netz.E):
        E_ohne_e = np.delete(netz.E, i, axis=0)
        f_max_ohne_e = np.delete(netz.f_max, i)
        b_ohne_e = np.delete(netz.b, i)
        L = kennzahlen.bestimme_laplace_matrix(E_ohne_e,netz.n)        
        anzahl, label = connected_components(L,directed=False)
        komponenten = [np.where(label==k)[0] for k in range(anzahl)]
        U_c = []
        bilanzen_c = []
        gamma_netz= 0
        for k in komponenten:
            # Netz anpassen
            maske = np.zeros(netz.n, dtype=bool)
            maske[k] = True
            slack = netz.SLACK_STANDARD
            if not maske[netz.SLACK_STANDARD]:
                slack = np.min(k)

            # Werte auf 0 setzen die nicht teil der Komponente sind
            p_last_c = np.where(maske, netz.p_last, 0)
            p_max_c = np.where(maske, netz.p_max, 0)
            p_il_c = np.where(maske, netz.p_il, 0)
            p_ref_c = np.where(maske, netz.p_ref, 0)
            p_last_c = np.where(maske, netz.p_last, 0)
            WS_c = netz.WS[maske[netz.WS]]
            SK_c = netz.SK[maske[netz.SK]]

            # Kanten anpassen
            kantenmaske = (maske[E_ohne_e[:,0].astype(int)-1] & maske[E_ohne_e[:,1].astype(int)-1])
            E_c = E_ohne_e[kantenmaske]
            b_c = b_ohne_e[kantenmaske]
            f_max_c = f_max_ohne_e[kantenmaske]

            #Index anpassungen
            global_zu_lokal = np.full(len(maske),-1)
            global_zu_lokal[maske] = np.arange(np.count_nonzero(maske))

            E_c[:, 0] = global_zu_lokal[E_c[:,0].astype(int)- 1] + 1
            E_c[:, 1] = global_zu_lokal[E_c[:,1].astype(int)- 1] + 1
            slack_c = global_zu_lokal[slack]



            # Berechnungen
            f_c, bilanz_c, gamma = lastfluss.berechne_dc_lastfluss_komplett(p_last_c, netz.xi, alpha, p_il_c, p_max_c, p_ref_c, WS_c, SK_c, b_c, E_c, slack_c, maske)
            U_c.append(kennzahlen.berechne_ueberlastung(f_c, f_max_c))
            bilanzen_c.append(bilanz_c)
            gamma_netz += gamma
        U = sum(U_c)
        L_nd = kennzahlen.berechne_nicht_gedeckte_last(bilanzen_c)
        ausgefallende_kante = f"Kante {netz.E[i,0].astype(int)} - {netz.E[i,1].astype(int)}"
        ergebnisse.append({"alpha": alpha, "Ausfall": ausgefallende_kante, "menge": "GT" if i in netz.E_gt else "Netz", "U": round(float(U), 4), 
                           "L_nd": round(float(L_nd), 4), "gamma": round(float(gamma_netz)), "Reserve": round(float(-bilanz))})

df_ul = pd.DataFrame(ergebnisse)
df_ul.to_csv("Ergebnisse/Ergebnisse_U_und_L_nd.csv", index=False, sep=';')