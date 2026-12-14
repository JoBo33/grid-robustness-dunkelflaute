# Grid Robustness – Dunkelflaute

## Voraussetzungen
- Python 3.14

## Installation (Windows)
1. Terminal öffnen und in den Projektordner wechseln.
2. Virtuelle Umgebung erstellen

    ```bash
    python -m venv venv
    # alternativ
    py -m venv venv

    # anschließend
    .\venv\Scripts\activate  
    ```
3. Benötigte Pakete installieren:

    ```bash
    pip install -r requirements.txt
    # alternativ
    pip install -r requirements.txt
    ```

## Ordnerstruktur

```
grid-robustness-dunkelflaute/
├── main.py
├── diagramme.py
├── kennzahlen.py
├── lastfluss.py
├── leistungsausgleich.py
├── netz.py
├── test.py
├── requirements.txt
├── README.md
└── Ergebnisse/
    ├── Ergebnisse_U_und_L_nd.csv
    ├── Ergebnisse_delta_a.csv
    └── Abbildungen/
```

## Ausführung

Zuerst die Berechnungen starten:
```bash
python main.py
# alternativ
py main.py
```

Das Skript berechnet Kennzahlen für verschiedene Dunkelflautenfaktoren und Leitungsausfälle. Die Ergebnisse werden als CSV-Dateien im Ordner Ergebnisse/ gespeichert.

Anschließend die Abbildungen erstellen:
```bash
python diagramme.py
# alternativ
py diagramme.py
```

Das Skript liest die CSV-Dateien ein und speichert die Abbildungen als PDF-Dateien in Ergebnisse/Abbildungen/.

Bei erneutem Ausführen werden vorhandene Dateien mit denselben Namen überschrieben.

## Parameter
Netz- und Modellparameter, darunter auch die Annahmen zu Erzeugung und Last, befinden sich in netz.py
