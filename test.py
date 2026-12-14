import pandapower.networks as pn
import pandapower as pp
import numpy as np

from lastfluss import dc_lastfluss
from netz import p_g, p_last, b, E, SLACK_STANDARD

net = pn.case39()
print("Knoten:", len(net.bus))
print("Leitungen:", len(net.line), "| Transformatoren:", len(net.trafo))
print("Generatoren:", len(net.gen), "| Externes Netz (Slack):", len(net.ext_grid))
print("Leitungsgrenzen (max_i_ka):")
print(net.line["max_i_ka"].describe())

pp.rundcpp(net)
print("Ergebnisse der Lastflussberechnung Leitungen:\n", net.res_line.p_from_mw)
print("Ergebnisse der Lastflussberechnung Transformatoren:\n", net.res_trafo.p_hv_mw)

p_test = p_g - p_last
lf = dc_lastfluss(p_test, b, E, SLACK_STANDARD)
print("Ergebnisse der DC-Lastflussberechnung:\n", lf)

lf_pp = {}
for idx, leitung in net.line.iterrows():
    von = leitung["from_bus"]
    nach = leitung["to_bus"]
    fluss = net.res_line.at[idx, "p_from_mw"]
    lf_pp [(von,nach)] = fluss
    lf_pp [(nach,von)] = -fluss #gegebenenfalls lauft der fluss in die andere richtung

for idx, trafo in net.trafo.iterrows():
    von = trafo["hv_bus"]
    nach = trafo["lv_bus"]
    fluss = net.res_trafo.at[idx, "p_hv_mw"]
    lf_pp [(von,nach)] = fluss
    lf_pp [(nach,von)] = -fluss #gegebenenfalls lauft der fluss in die andere richtung

lf_ref = np.array([
    lf_pp[(int(u) - 1, int(v) - 1)] # -1 da pandapower 0 basiert ist
    for u, v in E[:, :2]
])

diff = lf - lf_ref
print("Maximale Abweichung [MW]:", round(np.max(np.abs(diff)),4))