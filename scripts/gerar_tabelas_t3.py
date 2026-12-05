#!/usr/bin/env python3
"""Tabelas e figuras do Trabalho 3 (Recozimento Simulado), a partir de:
  resultados_t3/resultados.csv      resumo do Recozimento Simulado por instancia (saida do programa meta)
  referencias_t3.csv                melhor valor conhecido por instancia (instancia,valor,fonte)
  resultados_longos/resultados.csv  resultados do Trabalho 2 (heuristica do T1, Branch-and-Bound, programacao dinamica)
Saidas em resultados_t3/: tabela_metricas.tex/.md, tabela_comparacao.tex/.md, fig_qualidade.pdf/.png, fig_tempos.pdf/.png
Uso (raiz do projeto): python3 scripts/gerar_tabelas_t3.py     (figuras exigem matplotlib)"""
import csv, sys

def ler(arq):
    try:
        return list(csv.DictReader(open(arq)))
    except FileNotFoundError:
        sys.exit(f"{arq} nao encontrado")

sa = {r["instancia"]: r for r in ler("resultados_t3/resultados.csv")}
t2 = {r["instancia"]: r for r in ler("resultados_longos/resultados.csv")}
ref = {}
for linha in open("referencias_t3.csv"):
    p = linha.strip().split(",", 2)
    if len(p) == 3: ref[p[0]] = (int(p[1]), p[2])
nomes = sorted(sa)
def virg(x, c=2): return f"{x:.{c}f}".replace(".", "{,}")
def esc(s): return s.replace("_", "\\_")
def tmpo(t):
    if t < 0.001: return "$<$0{,}001"
    if t < 10: return virg(t, 3)
    if t < 100: return virg(t, 1)
    return f"{t:.0f}"

linhas = []
for nome in nomes:
    r, q = sa[nome], t2.get(nome, {})
    melhor, media, desv = int(r["melhor"]), float(r["media"]), float(r["desvio"])
    conhecido, fonte = ref[nome]
    if melhor > conhecido: conhecido, fonte = melhor, "Recozimento Simulado (Trabalho 3)"
    d = dict(nome=nome, n=int(r["n"]), melhor=melhor, media=media, desvio=desv, pior=int(r["pior"]),
             tempo=float(r["tempo_medio"]), vezes=int(r["vezes_melhor"]), exec=int(r["execucoes"]),
             conhecido=conhecido, fonte=fonte,
             gap_melhor=100.0 * (conhecido - melhor) / conhecido, gap_media=100.0 * (conhecido - media) / conhecido,
             heur=int(q["heur"]) if q else None, t_heur=float(q["t_heur"]) if q else None,
             bb=int(q["bb_valor"]) if q and q["bb_valor"] else None, bb_t=float(q["bb_tempo"]) if q and q["bb_tempo"] else None,
             dp_t=float(q["dp_tempo"]) if q and q["dp_ok"] == "1" else None,
             otimo=int(q["otimo"]) if q and q["otimo"] else None)
    linhas.append(d)

# ---------- Tabela de metricas (as pedidas no enunciado) ----------
tx = ["\\begin{tabular}{lrrrrrrrr}\\hline",
      "Instância & $n$ & Conhecido & Melhor & Média & Afast. melhor (\\%) & Afast. média (\\%) & Vezes & Tempo (s) \\\\\\hline"]
md = ["| Instância | n | Melhor conhecido | Melhor | Média | Desvio | Afast. melhor % | Afast. média % | Vezes melhor | Tempo médio (s) | Fonte do conhecido |",
      "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
for d in linhas:
    tx.append(f"{esc(d['nome'])} & {d['n']} & {d['conhecido']} & {d['melhor']} & {virg(d['media'],1)} & {virg(d['gap_melhor'])} & "
              f"{virg(d['gap_media'])} & {d['vezes']}/{d['exec']} & {tmpo(d['tempo'])} \\\\")
    md.append(f"| {d['nome']} | {d['n']} | {d['conhecido']} | {d['melhor']} | {d['media']:.1f} | {d['desvio']:.2f} | {d['gap_melhor']:.2f} | "
              f"{d['gap_media']:.2f} | {d['vezes']}/{d['exec']} | {d['tempo']:.3f} | {d['fonte']} |")
tx.append("\\hline\\end{tabular}")
open("resultados_t3/tabela_metricas.tex", "w").write("\n".join(tx) + "\n")
open("resultados_t3/tabela_metricas.md", "w").write("\n".join(md) + "\n")
print("\n".join(md))

# ---------- Tabela de comparacao com os trabalhos anteriores ----------
tc = ["\\begin{tabular}{lrrrrrrrr}\\hline",
      "Instância & Conhecido & Heur. T1 & B\\&B 15 min & Ótimo (DP) & SA melhor & SA média & DP (s) & SA (s) \\\\\\hline"]
mc = ["| Instância | Conhecido | Heurística T1 | B&B (15 min) | Ótimo (DP) | SA melhor | SA média | Tempo DP (s) | Tempo SA (s) |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
for d in linhas:
    bb = d["bb"] if d["bb"] is not None else "---"
    ot = d["otimo"] if d["otimo"] is not None else "---"
    dpt = tmpo(d["dp_t"]) if d["dp_t"] is not None else "---"
    tc.append(f"{esc(d['nome'])} & {d['conhecido']} & {d['heur']} & {bb} & {ot} & {d['melhor']} & {virg(d['media'],1)} & {dpt} & {tmpo(d['tempo'])} \\\\")
    mc.append(f"| {d['nome']} | {d['conhecido']} | {d['heur']} | {bb} | {ot} | {d['melhor']} | {d['media']:.1f} | "
              f"{d['dp_t'] if d['dp_t'] is not None else '---'} | {d['tempo']:.3f} |")
tc.append("\\hline\\end{tabular}")
open("resultados_t3/tabela_comparacao.tex", "w").write("\n".join(tc) + "\n")
open("resultados_t3/tabela_comparacao.md", "w").write("\n".join(mc) + "\n")
print("\nresultados_t3/tabela_*.tex e .md gerados")

# ---------- Tabelas do ajuste de parametros (se existirem) ----------
import os
if os.path.exists("resultados_t3/ajuste_etapa1_resumo.csv") and os.path.exists("resultados_t3/ajuste_etapa2_resumo.csv"):
    e1 = ler("resultados_t3/ajuste_etapa1_resumo.csv")
    t0s = sorted({float(r["t0"]) for r in e1}); tfs = sorted({float(r["tf"]) for r in e1})
    g = {(float(r["t0"]), float(r["tf"])): float(r["gap_medio"]) for r in e1}
    melhor_cfg = min(g, key=g.get)
    t = ["\\begin{tabular}{r" + "r" * len(tfs) + "}\\hline", "$T_0$ \\textbackslash\\ $T_f$ & " + " & ".join(f"{x:g}".replace(".", "{,}") for x in tfs) + " \\\\\\hline"]
    for a in t0s:
        cel = []
        for b in tfs:
            v = virg(g[(a, b)], 3)
            cel.append("\\textbf{" + v + "}" if (a, b) == melhor_cfg else v)
        t.append(f"{a:g}".replace(".", "{,}") + " & " + " & ".join(cel) + " \\\\")
    t.append("\\hline\\end{tabular}")
    open("resultados_t3/tabela_ajuste1.tex", "w").write("\n".join(t) + "\n")
    e2 = ler("resultados_t3/ajuste_etapa2_resumo.csv")
    t = ["\\begin{tabular}{rrrr}\\hline", "Varreduras & Afast. médio (\\%) & Afast. da melhor (\\%) & Tempo médio (s) \\\\\\hline"]
    for r in sorted(e2, key=lambda r: float(r["varreduras"])):
        t.append(f"{int(float(r['varreduras']))} & {virg(float(r['gap_medio']),3)} & {virg(float(r['gap_melhor']),3)} & {virg(float(r['tempo_medio']),3)} \\\\")
    t.append("\\hline\\end{tabular}")
    open("resultados_t3/tabela_ajuste2.tex", "w").write("\n".join(t) + "\n")
    print("tabelas do ajuste geradas; melhor (T0, Tf) =", melhor_cfg)

# ---------- Figuras ----------
try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
except ImportError:
    sys.exit("matplotlib nao instalado: tabelas geradas, figuras puladas (pip install matplotlib)")
AZUL, CINZA, CLARO = "#1f5fa8", "#555555", "#b5b5b5"
rot = [d["nome"].split("_", 1)[1].replace("TORO_", "TORO ").replace("x", "×") if "TORO" in d["nome"] else d["nome"].split("_", 1)[1] for d in linhas]
rot = [d["nome"][:2] + " " + r for d, r in zip(linhas, rot)]
x = list(range(len(linhas))); larg = 0.27
fig, ax = plt.subplots(figsize=(6.6, 3.1))
ax.bar([i - larg for i in x], [d["heur"] / d["conhecido"] for d in linhas], larg, color=CLARO, label="Heurística do Trabalho 1")
xb = [i for i, d in zip(x, linhas) if d["bb"] is not None]
ax.bar(xb, [d["bb"] / d["conhecido"] for d in linhas if d["bb"] is not None], larg, color=CINZA, label="Branch-and-Bound (15 min)")
ax.bar([i + larg for i in x], [d["media"] / d["conhecido"] for d in linhas], larg, color=AZUL, label="Recozimento Simulado (média)")
ax.set_xticks(x); ax.set_xticklabels(rot, rotation=40, ha="right", fontsize=7)
ax.set_ylim(0.5, 1.03); ax.set_ylabel("valor / melhor conhecido"); ax.grid(axis="y", alpha=0.25)
ax.legend(fontsize=7, ncol=3, loc="lower center", bbox_to_anchor=(0.5, 1.0), frameon=False)
plt.tight_layout(); plt.savefig("resultados_t3/fig_qualidade.pdf"); plt.savefig("resultados_t3/fig_qualidade.png", dpi=150); plt.close()

fig, ax = plt.subplots(figsize=(6.6, 3.0))
ax.bar([i - larg for i in x], [max(d["t_heur"], 1e-6) for d in linhas], larg, color=CLARO, label="Heurística do Trabalho 1")
xd = [i for i, d in zip(x, linhas) if d["dp_t"] is not None]
ax.bar(xd, [d["dp_t"] for d in linhas if d["dp_t"] is not None], larg, color=CINZA, label="Programação dinâmica (onde roda)")
ax.bar([i + larg for i in x], [d["tempo"] for d in linhas], larg, color=AZUL, label="Recozimento Simulado (por execução)")
ax.set_yscale("log"); ax.set_ylabel("tempo (s)")
ax.set_xticks(x); ax.set_xticklabels(rot, rotation=40, ha="right", fontsize=7); ax.grid(axis="y", alpha=0.25); ax.legend(fontsize=7, loc="upper left")
ax.set_ylim(top=3000)
plt.tight_layout(); plt.savefig("resultados_t3/fig_tempos.pdf"); plt.savefig("resultados_t3/fig_tempos.png", dpi=150); plt.close()
print("figuras geradas: resultados_t3/fig_qualidade.* e fig_tempos.*")
