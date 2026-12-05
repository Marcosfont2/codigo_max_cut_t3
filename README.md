## Trabalho 3: Recozimento Simulado

Parte do código do trabalho 2 foi reaproveitado e utilizado para fins de comparação. Arquivos dele estão presentes nesse repositório, mas o relativos à metaheurística do trabalho 3 estão descritos abaixo.

Metaheurística em `meta.cpp` + `recozimento.hpp` (usa `grafo.hpp` e `heuristica_t1.hpp`). Mesmas 12 instâncias de `instancias_longas/` utiliadas no trabalho 2.
Com a mesma semente e o mesmo número de varreduras, o resultado (valores de corte) é idêntico em qualquer máquina; só os tempos mudam.

```
g++ -std=c++17 -O2 -o meta meta.cpps
./meta                                              # menu para escolher a instância
./meta instancias_longas/11_G32                     # 10 execuções, parâmetros adotados (T0=0.7, Tf=0.15, 20000 varreduras)
./meta <instancia> [saida] [--execucoes R] [--varreduras S] [--t0 X] [--tf Y] [--semente K] [--csv arq] [--ref V]
```

A tela mostra, por instância: valor de cada execução, melhor, média, desvio, tempo médio, quantas execuções atingiram o melhor, afastamento para o melhor conhecido (lido de `referencias_t3.csv`), conferência do valor e a partição da melhor solução; tudo é salvo em `resultados_t3/<instancia>.txt`.

Reproduzir o experimento do relatório:

```
bash scripts/rodar_experimentos_t3.sh        # 12 instâncias x 10 execuções (~5 min); apague resultados_t3/ para refazer
python3 scripts/gerar_tabelas_t3.py          # tabelas e figuras (usa também resultados_longos/resultados.csv, do Trabalho 2)
bash scripts/ajuste_parametros.sh            # ajuste de T0 e Tf (etapa 1) em instâncias de ajuste
bash scripts/ajuste_etapa2.sh 0.7 0.15       # ajuste do número de varreduras (etapa 2)
```
