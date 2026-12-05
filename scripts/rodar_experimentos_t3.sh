#!/bin/bash
# Roda o Recozimento Simulado (parametros adotados: T0=0.7, Tf=0.15, 20000 varreduras, 10 execucoes) nas 12 instancias.
# Retomavel: instancias ja presentes em resultados_t3/resultados.csv sao puladas.
# Uso (raiz do projeto): bash scripts/rodar_experimentos_t3.sh [varreduras] [execucoes]
set -e
S=${1:-20000}; R=${2:-10}
g++ -std=c++17 -O2 -o meta meta.cpp
mkdir -p resultados_t3
for f in instancias_longas/*; do
  nome=$(basename "$f")
  if [ -f resultados_t3/resultados.csv ] && grep -q "^$nome," resultados_t3/resultados.csv; then continue; fi
  echo ">>> $nome"
  ./meta "$f" "resultados_t3/$nome.txt" --execucoes $R --varreduras $S --t0 0.7 --tf 0.15 --csv resultados_t3/resultados.csv 2>/dev/null \
     | grep -E "^Melhor valor|^Media|^Tempo medio|^Execucoes|^Afastamento|^Conferencia"
done
echo "Concluido."
