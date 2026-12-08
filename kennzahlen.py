import numpy as np

def berechne_delta_a (E_ohne_e, n, lambda_ref):
    """
    Berechnet die Veränderung der algebraischen Konnektivität zwischen Ausfall und Referenzzustand.

    Parameter:
    E : np.ndarray
        Kanten des Referenzzustands.
    E_ohne_e : np.ndarray
        Kanten des Ausfallzustands.
    n : int
        Anzahl der Knoten im Netzwerk.

    Rückgabe:
    float
        Die Veränderung der algebraischen Konnektivität (delta_a).
    """
    L_ohne_e = bestimme_laplace_matrix(E_ohne_e, n)
    eigenwerte_ohne_e, _ = np.linalg.eig(L_ohne_e)
    lambda_2_von_E_ohne_e = np.sort(eigenwerte_ohne_e)[1]
    if lambda_2_von_E_ohne_e < 1e-10:
        lambda_2_von_E_ohne_e = 1e-10
    delta_a = (lambda_ref - lambda_2_von_E_ohne_e) / lambda_ref
    return delta_a


def berechne_ref_lambda_2(E, n):
    """
    Berechnet den Referenzwert der algebraischen Konnektivität (lambda_2) für das Netzwerk.

    Parameter:
    E : np.ndarray
        Kanten des Netzwerks.
    n : int
        Anzahl der Knoten im Netzwerk.

    Rückgabe:
    float
        Der Referenzwert der algebraischen Konnektivität (lambda_2).
    """
    L = bestimme_laplace_matrix(E, n)
    eigenwerte, _ = np.linalg.eig(L)
    lambda_2_von_E = np.sort(eigenwerte)[1]
    return lambda_2_von_E

def bestimme_laplace_matrix(E, n):
    """
    Bestimmt die Laplace-Matrix eines Netzwerks.

    Parameter:
    E : np.ndarray
        Kanten des Netzwerks.
    n : int
        Anzahl der Knoten im Netzwerk.

    Rückgabe: np.ndarray
        Die Laplace-Matrix des Netzwerks.
    """
    A = np.zeros((n, n))
    for i in range(E.shape[0]):
        A[E[i, 0].astype(int)-1, E[i, 1].astype(int)-1] = 1
        A[E[i, 1].astype(int)-1, E[i, 0].astype(int)-1] = 1
    L = np.diag(np.sum(A, axis=1)) - A
    return L

def berechne_ueberlastung(f, f_max):
    """
    Berechnet die Überlastung der Leitungen im Netzwerk.

    Parameter:
    f : np.ndarray
        Flüsse in den Leitungen.
    f_max : np.ndarray
        Maximale Flüsse in den Leitungen.

    Rückgabe:
    float
        Die Überlastung der Leitungen im Netzwerk.
    """
    U = np.sum(np.maximum(0, (np.abs(f)-f_max)/f_max))
    return U

def berechne_nicht_gedeckte_last(Bilanzen_der_Komponenten):
    """
    Berechnet die nicht gedeckte Last im Netzwerk.

    Parameter:
    Bilanzen_der_Komponenten : list
        Liste der Bilanzen der einzelnen Komponenten im Netzwerk.

    Rückgabe:
    float
        Die nicht gedeckte Last im Netzwerk.
    """
    L_nd = 0
    for k in Bilanzen_der_Komponenten:
        L_nd += max(0, k)
    return L_nd