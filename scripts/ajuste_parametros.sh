#!/bin/bash
# Ajuste de parametros do Recozimento Simulado (T0 e Tf), em duas etapas, com instancias de AJUSTE
# (sementes e formatos diferentes das instancias de teste). O otimo dessas instancias vem da DP do Trabalho 2.
# Uso (raiz do projeto): bash scripts/ajuste_parametros.sh
set -e
g++ -std=c++17 -O2 -o exato exato.cpp
g++ -std=c++17 -O2 -o meta meta.cpp
g++ -std=c++17 -O2 -o gerador_t2 gerador_t2.cpp
mkdir -p instancias_ajuste resultados_t3
[ -f instancias_ajuste/AJ1_ALE_n100 ]    || ./gerador_t2 aleatorio 100 200 2 1   > instancias_ajuste/AJ1_ALE_n100
[ -f instancias_ajuste/AJ2_PM1_n120 ]    || ./gerador_t2 aleatorio 120 240 2 pm1 > instancias_ajuste/AJ2_PM1_n120
[ -f instancias_ajuste/AJ3_TORO_8x100 ]  || ./gerador_t2 toro 8 100 2            > instancias_ajuste/AJ3_TORO_8x100
[ -f instancias_ajuste/AJ4_TORO_6x500 ]  || ./gerador_t2 toro 6 500 2            > instancias_ajuste/AJ4_TORO_6x500
[ -f instancias_ajuste/AJ5_TORO_5x5000 ] || ./gerador_t2 toro 5 5000 2           > instancias_ajuste/AJ5_TORO_5x5000
# otimo de cada instancia de ajuste (DP exata)
: > instancias_ajuste/otimos.csv
for f in instancias_ajuste/AJ*; do
  v=$(./exato "$f" resultados_t3/ajuste_tmp.txt --algoritmo dp --tempo 300 | grep "Valor otimo" | sed 's/Valor otimo: \([-0-9]*\).*/\1/')
  echo "$(basename $f),$v" >> instancias_ajuste/otimos.csv
done
cat instancias_ajuste/otimos.csv
rm -f resultados_t3/ajuste_etapa1.csv resultados_t3/ajuste_etapa2.csv
# Etapa 1: grade de T0 x Tf com 5000 varreduras, 5 execucoes por instancia
for t0 in 0.5 0.7 1 2; do for tf in 0.1 0.15 0.2 0.3; do
  while IFS=, read nome otimo; do
    ./meta instancias_ajuste/$nome resultados_t3/ajuste_tmp.txt --execucoes 5 --varreduras 5000 --t0 $t0 --tf $tf --ref $otimo \
        --csv resultados_t3/ajuste_etapa1.csv > /dev/null 2>&1
  done < instancias_ajuste/otimos.csv
done; done
python3 scripts/resumo_ajuste.py resultados_t3/ajuste_etapa1.csv t0,tf
echo "Escolha T0 e Tf da etapa 1 e rode a etapa 2 (varreduras):  bash scripts/ajuste_etapa2.sh T0 Tf"
