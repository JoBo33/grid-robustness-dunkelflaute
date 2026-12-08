import numpy as np

def berechne_netto_last(p_last, xi, alpha):
    """
    Berechnet die Netto-Last für das Netz unter Berücksichtigung der Lasten, Dunkelflaute und installierten Erzeugungskapazität.
    
    Parameter:
    p_last : np.ndarray
        Vektor der Lasten an den Knoten.
    xi : float
        Faktor zur Berücksichtigung der installierten Erzeugungskapazität in den Verteilnetzen.
    alpha : float
        Faktor zur Berücksichtigung der Dunkelflaute.
        
    Rückgabe:
    p_netto : np.ndarray
        Vektor der Netto-Last an den Knoten.
    """
    p_netto = p_last - (xi * alpha * p_last)
    return p_netto

def berechne_erzeugung_vor_ausgleich(alpha, p_il):
    """
    Berechnet die Erzeugungskapazität vor dem Leistungsausgleich unter Berücksichtigung der Dunkelflaute.
    
    Parameter:
    alpha : float
        Faktor zur Berücksichtigung der Dunkelflaute.
    p_il : np.ndarray
        Vektor der installierten Erzeugungskapazität (erneuerbarer Energien) an den Knoten.
        
    Rückgabe:
    p_erzeugung_vor_ausgleich : np.ndarray
        Vektor der Erzeugungskapazität (erneuerbarer Energien) vor dem Leistungsausgleich an den Knoten.
    """
    p_erzeugung_vor_ausgleich = alpha * p_il
    return p_erzeugung_vor_ausgleich

def berechne_gewichte_vor_ausgleich(p_erzeugung_vor_ausgleich, p_last_netto):
    """
    Berechnet die Gewichte für den Leistungsausgleich basierend auf der Erzeugungskapazität vor dem Ausgleich und der Netto-Last.
    
    Parameter:
    p_erzeugung_vor_ausgleich : np.ndarray
        Vektor der Erzeugungskapazität (erneuerbarer Energien) vor dem Leistungsausgleich an den Knoten.
    p_last_netto : np.ndarray
        Vektor der Netto-Last an den Knoten.
        
    Rückgabe:
    gewichte : np.ndarray
        Vektor der Gewichte für den Leistungsausgleich an den Knoten.
    """
    gewichte = p_erzeugung_vor_ausgleich - p_last_netto
    return gewichte

def berechne_beta(p_ref):
    """
    Berechnet den Faktor beta für den Leistungsausgleich basierend auf den Referenzwerten der Erzeugungskapazität.
    
    Parameter:
    p_ref : np.ndarray
        Vektor der Referenzwerte der Erzeugungskapazität der steuerbaren Kraftwerke.
        
    Rückgabe:
    beta : float
        Faktor beta für den Leistungsausgleich.
    """
    summe = np.sum(p_ref)
    if summe == 0:
        return np.zeros(len(p_ref))
    else:
        return p_ref / summe

def berechne_gamma(gewichte_vor_ausgleich):
    """
    Berechnet den Faktor gamma für den Leistungsausgleich basierend auf den Gewichten vor dem Ausgleich.
    
    Parameter:
    gewichte_vor_ausgleich : np.ndarray
        Vektor der Gewichte für den Leistungsausgleich an den Knoten.
        
    Rückgabe:
    gamma : float
        Die fehlende Leistung gamma
    """
    gamma = max(0, - np.sum(gewichte_vor_ausgleich))
    return gamma

def bereche_erzeugungsleistung(alpha, beta, gamma, p_il, p_ref, p_max, p_erzeugung_vor_ausgleich, p_last_netto, WS, SK):
    """
    Berechnet für den Ausgleich die Erzeugungsleistung der Kraftwerke.
    
    Parameter:
    alpha : float
        Faktor zur Berücksichtigung der Dunkelflaute.
    beta : np.ndarray
        Vektor der Faktoren beta für den Leistungsausgleich an den Knoten.
    gamma : float
        Faktor gamma für den Leistungsausgleich.
    p_il : np.ndarray
        Vektor der installierten Erzeugungskapazität (erneuerbarer Energien) an den Knoten.
    p_ref : np.ndarray
        Vektor der Referenzwerte der Erzeugungskapazität der steuerbaren Kraftwerke.
    p_max : np.ndarray
        Vektor der maximalen Erzeugungskapazität der steuerbaren Kraftwerke.
    p_erzeugung_vor_ausgleich : np.ndarray
        Vektor der Erzeugungskapazität (erneuerbarer Energien) vor dem Leistungsausgleich an den Knoten.
    p_last_netto : np.ndarray
        Vektor der Netto-Last an den Knoten.
    WS : np.ndarray
        Indizes der Knoten mit Wind- und Solarparks.
    SK : np.ndarray
        Indizes der Knoten mit steuerbaren Kraftwerken.
        
    Rückgabe:
    p_g : np.ndarray
        Vektor der Erzeugungsleistung der steuerbaren Kraftwerke nach dem Leistungsausgleich an den Knoten.
    """
    p = np.zeros(p_il.shape[0])
    if alpha > 0 and np.sum(p_erzeugung_vor_ausgleich[WS]) > 0: # Wenn in der Komponente einen Wind- oder Solarpark besitzt.
        p[WS] = alpha * p_il[WS] * min(1,np.sum(p_last_netto)/np.sum(p_erzeugung_vor_ausgleich[WS]))
    for i in SK:
        if gamma <= np.sum(p_ref):
            p[i] = beta[i] * gamma
        else:
            reserve = np.sum(p_max) - np.sum(p_ref)
            p[i] = p_ref[i] + (p_max[i] - p_ref[i])*min(1, 1 if reserve <= 0 else (gamma - np.sum(p_ref))/reserve)
    return p

def berechne_bilanz(gamma, p_max):
    """
    Berechnet die Bilanz der Erzeugungsleistung vor dem Leistungsausgleich.
    
    Parameter:
    gamma : float
        Die fehlende Leistung gamma.
    p_max : np.ndarray
        Vektor der maximalen Erzeugungskapazität der steuerbaren Kraftwerke.
        
    Rückgabe:
    l_bilanz : float
        Die Bilanz der Erzeugungsleistung vor dem Leistungsausgleich.
    """
    l_bilanz = gamma - np.sum(p_max)
    return l_bilanz

def berechne_reduzierte_last(p_last_netto, l_bilanz):
    """
    Berechnet die reduzierte Last nach dem Leistungsausgleich.
    
    Parameter:
    p_last_netto : np.ndarray
        Vektor der Netto-Last an den Knoten.
    l_bilanz : float
        Die Bilanz der Erzeugungsleistung vor dem Leistungsausgleich.
        
    Rückgabe:
    p_last_reduziert : np.ndarray
        Vektor der reduzierten Last an den Knoten nach dem Leistungsausgleich.
    """
    if np.sum(p_last_netto) == 0:
        return p_last_netto
    eta = p_last_netto / np.sum(p_last_netto)
    p_last_reduziert = p_last_netto - eta * max(0, l_bilanz)
    return p_last_reduziert


