import numpy as np

def dc_loadflow(p, b, E):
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

    slack_node = 30  # Knoten 31 als Slack-Knoten siehe Abschnitt 3.4
    L_w_reduced = np.delete(L_w,slack_node, axis=0)
    L_w_reduced = np.delete(L_w_reduced,slack_node, axis=1)
    p_reduced = np.delete(p, slack_node)
    theta_reduced = np.linalg.inv(L_w_reduced)@p_reduced
    theta = np.insert(theta_reduced, slack_node, 0) 
    f = b * (theta[E[:,0].astype(int)-1] - theta[E[:,1].astype(int)-1])
    return f