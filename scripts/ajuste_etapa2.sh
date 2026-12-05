#!/bin/bash
# Etapa 2 do ajuste: com T0 e Tf fixos, varia o numero de varreduras (orcamento) para ver o ganho de qualidade x tempo.
# Uso: bash scripts/ajuste_etapa2.sh T0 Tf
set -e
T0=${1:-2}; TF=${2:-0.2}
rm -f resultados_t3/ajuste_etapa2.csv
for S in 1000 5000 20000; do
  while IFS=, read nome otimo; do
    ./meta instancias_ajuste/$nome resultados_t3/ajuste_tmp.txt --execucoes 5 --varreduras $S --t0 $T0 --tf $TF --ref $otimo \
        --csv resultados_t3/ajuste_etapa2.csv > /dev/null 2>&1
  done < instancias_ajuste/otimos.csv
done
python3 scripts/resumo_ajuste.py resultados_t3/ajuste_etapa2.csv varreduras
