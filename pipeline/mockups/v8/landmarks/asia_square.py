"""Asia Square (2011/2013, Denton Corker Marshall) - twin glass towers, each a 3x3 bundle of square tubes whose
tops step down (Tower 1 195-221 m, Tower 2 / Westin 183-228 m), clad in grey-blue glass with fine silver
vertical fins, on a 20 m podium along Marina View.  Data: OSM towers w407941850 / w407941851 with their nine
stepped building:parts each, and podium r21584413 (20 m) - all heights from OSM.
"""


def build(k, item):
    g = k.osm_massing(["w407941850", "w407941851"], mat="#8FA8B6:3", roof="#B7C6CF", podium="glass")
    g.add(k.osm_massing(["r21584413"], mat="glass", roof="#AFC0CB", default_h=20.0))
    return g
