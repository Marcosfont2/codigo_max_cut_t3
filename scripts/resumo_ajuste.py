#!/usr/bin/env python3
"""Resume o CSV de ajuste: media, sobre as instancias de ajuste, do afastamento medio (%) e do afastamento da melhor (%)
para cada combinacao dos parametros indicados. Uso: python3 scripts/resumo_ajuste.py arquivo.csv t0,tf"""
import csv, sys
from collections import defaultdict
arq, chaves = sys.argv[1], sys.argv[2].split(",")
grupos = defaultdict(list)
for r in csv.DictReader(open(arq)):
    grupos[tuple(float(r[c]) for c in chaves)].append(r)
linhas = []
for k, rs in grupos.items():
    gm = sum(float(r["gap_media"]) for r in rs) / len(rs)
    gb = sum(float(r["gap_melhor"]) for r in rs) / len(rs)
    tm = sum(float(r["tempo_medio"]) for r in rs) / len(rs)
    vz = sum(int(r["vezes_melhor"]) for r in rs) / len(rs)
    linhas.append((gm, gb, tm, vz, k))
linhas.sort()
print("  ".join(chaves), "| gap medio %", "gap melhor %", "tempo medio (s)", "vezes melhor (de 5)")
for gm, gb, tm, vz, k in linhas:
    print("  ".join(f"{x:g}" for x in k), f"| {gm:.4f}  {gb:.4f}  {tm:.4f}  {vz:.1f}")
with open(arq.replace(".csv", "_resumo.csv"), "w") as f:
    f.write(",".join(chaves) + ",gap_medio,gap_melhor,tempo_medio,vezes_melhor\n")
    for gm, gb, tm, vz, k in sorted(linhas, key=lambda x: x[4]):
        f.write(",".join(f"{x:g}" for x in k) + f",{gm:.5f},{gb:.5f},{tm:.5f},{vz:.2f}\n")
