"""Controllo indipendente delle 4 torrette sullo STL, dalle quote fisiche BX (mm).
Eseguire con lo stesso ambiente di check_vincoli.py: python case/check_appoggi_bx.py
"""
from pathlib import Path
from check_vincoli import load, m3


def verifica(stl):
    # Proietta TUTTA la plastica presente nei 4 mm occupati dal metallo.
    strato = m3.Manifold.cube((160, 80, 4)).translate((-80, -40, 3.5))
    contorni = (load(stl) ^ strato).project().to_polygons()
    interni = sorted((p for p in contorni if abs(p[:, 1].mean()) < 22.5), key=lambda p: p[:, 0].mean())
    assert len(interni) == 6, 'Attesi due perni + quattro torrette dentro la larghezza della piastra'
    perni, torrette = interni[:2], interni[2:]
    centri = [(p.max(0) + p.min(0))/2 for p in perni]
    x, y = (centri[0] + centri[1])/2
    assert abs(abs(centri[0][1] - centri[1][1]) - 25.01) < 0.05
    # Primo bordo: dal centro del foro piccolo al suo bordo destro e poi al taglio.
    t1 = x + 6.2/2 + 14.5
    t2 = t1 + 6 + 22.22
    for i, p in enumerate(torrette):
        bordo, verso = (t1, 1) if i < 2 else (t2, -1)
        gioco = min(p[:, 0].min() - bordo, bordo + 6 - p[:, 0].max())
        prof = 45/2 - verso*(p[:, 1] - y)
        assert gioco > 1.65, f'Torretta {i+1}: margine laterale insufficiente ({gioco:.2f} mm)'
        assert prof.min() > 0 and prof.max() < 24.5 - 6/2, f'Torretta {i+1} fuori dal tratto rettilineo del taglio'
        print(f'T{i//2+1}: margine laterale minimo {gioco:.2f} mm')
    return perni, torrette


if __name__ == '__main__':
    verifica(Path(__file__).resolve().parents[1] / 'stl/open-crimp-wh-c06/open-crimp-wh-c06-base.stl')
