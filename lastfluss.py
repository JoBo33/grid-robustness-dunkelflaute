import numpy as np
import leistungsausgleich as la

def dc_lastfluss(p, b, E, slack):
    """
    Berechnet den Lastfluss für ein gegebenes Netz mit der DC-Lastflussmethode.
    
    Parameter:
    p : np.ndarray
        Vektor der Lasten an den Knoten.
    b : np.ndarray
        Vektor der Suszeptanzen der Leitungen und Transformatoren.
    E : np.ndarray
        Matrix der Leitungen und Transformatorendes Netzes.
        
    Rückgabe:
    f : np.ndarray
        Vektor der Flüsse in den Kanten.
    """
    A_w = np.zeros((len(p), len(p)))  # gewichtete Adjazenzmatrix initialisieren

    for i in range(E.shape[0]):
        start_node = int(E[i, 0]) - 1  
        target_node = int(E[i, 1]) - 1    
        A_w[start_node, target_node] = b[i]
        A_w[target_node, start_node] = b[i]  # da symmetrisch
    L_w = np.diag(np.sum(A_w, axis=1)) - A_w  # gewichtete Laplace-Matrix


    L_w_reduced = np.delete(L_w,slack, axis=0)
    L_w_reduced = np.delete(L_w_reduced,slack, axis=1)
    p_reduced = np.delete(p, slack)
    theta_reduced = np.linalg.inv(L_w_reduced)@p_reduced
    theta = np.insert(theta_reduced, slack, 0) 
    f = b * (theta[E[:,0].astype(int)-1] - theta[E[:,1].astype(int)-1])
    return f


def berechne_dc_lastfluss_komplett(p_last, xi, alpha, p_il, p_max, p_ref, WS, SK, b, E, slack, maske=None):
        """
        Berechnet den DC-Lastfluss nach dem Leistungsausgeleich.

        Bestimmt zunächst die Netto-Last und die Erzeugungsleistung der Kraftwerke. 
        Anschließend wird die Bilanz berechnet und bei Bedarf die Last reduziert. 
        Aus den daraus resultierenden Einspeisungen und Lasten werden die Flüsse im Netwerk bestimmt.

        Parameter:
        p_last : np.ndarray
            Vektor der Lasten an den Knoten
        xi : float
            Faktor zur Berücksichtigung der installierten Erzeugungskapazität in den Verteilnetzen.
        alpha : float
            Faktor zur Berücksichtigung der Dunkelflaute.
        p_il : np.nddarray
            Vektor der installierten Erzeugungskapazitäten erneuerbarer Energien. 
        p_max : np.ndarray
            Vektor der maximalen Erzeugungsleistung der steuerbaren Kraftwerke.
        p_ref : np.ndarray
            Vektor der Referenzerzeugungsleistung der steuerbaren Kraftwerke.
        WS : np.ndarray
            Indizes der Knoten mit Wind- und Solarparks.
        SK : np.ndarray
            Indizes der Knoten mit steuerbaren Kraftwerken.
        b : np.ndarray
            Vektor der Suszeptanzen der Kanten. 
        E : np:ndarray
            Matrix der Kanten des Netzwerks.
        slack : int
            Index des Slack-Knotens.
        makse : np.ndarray, optional
            Boolsche Maske zur Auswahl der Knoten einer Netzkomponente. 
            Wird sie angegeben, werden die Knotenwerte vor der Lastflussberechnung 
            auf diese Komponente eigneschränkt.

        Rückgabe:
        f : np.ndarray
            Vektor der Flüsse in den Kanten. 
        bilanz : float
            Bilanz aus der benötigten Leistung und maximaler Erzeugungsleistung. 
            (Ein positiver Wert entspricht einer nicht gedeckten Leistung.) 
        gamma : float
            fehlende Leistung vor dem Leistungsausgleich. 
        """
        p_last_netto = la.berechne_netto_last(p_last, xi, alpha)
        p_erz_vor_ausgleich = la.berechne_erzeugung_vor_ausgleich(alpha, p_il)
        p_vor_ausgleich = la.berechne_gewichte_vor_ausgleich(p_erz_vor_ausgleich, p_last_netto)
        gamma = la.berechne_gamma(p_vor_ausgleich)
        bilanz = la.berechne_bilanz(gamma,p_max)
        p_last_red = la.berechne_reduzierte_last(p_last_netto, bilanz)
        beta = la.berechne_beta(p_ref)
        p_erz = la.bereche_erzeugungsleistung(alpha,beta, gamma, p_il, p_ref, p_max, p_erz_vor_ausgleich,p_last_netto, WS, SK)
        p = p_erz - p_last_red

        #Netz verkleinern für den Lastfluss falls zerfallen
        if maske is not None:
             p = p[maske]

        f = dc_lastfluss(p, b, E, slack)
        return f, bilanz, gamma