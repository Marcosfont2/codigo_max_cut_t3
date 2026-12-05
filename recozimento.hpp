
#pragma once
#include "grafo.hpp"
#include "heuristica_t1.hpp"

struct ParamsSA {
    double t0 = 0.7;            // temperatura inicial (em unidades do peso medio |w|)
    double tf = 0.15;           // temperatura final
    ll varreduras = 20000;       // numero de varreduras (orcamento da execucao)
    uint64_t semente = 1;
};

struct ResultadoSA {
    ll valor = 0;
    vector<int> lado;
    double tempo = 0;           // segundos
    double tempoMelhor = 0;     // instante aproximado em que a melhor solucao apareceu
    ll aceitos = 0, tentativas = 0;
};

// Gerador xorshift64* (determinístico e igual em qualquer plataforma).
struct Xorshift {
    uint64_t s;
    explicit Xorshift(uint64_t semente) : s(semente * 0x9E3779B97F4A7C15ULL + 0x1234567ULL) {
        if (s == 0) s = 88172645463325252ULL;
        for (int i = 0; i < 8; i++) proximo();
    }
    uint64_t proximo() {
        s ^= s >> 12;
        s ^= s << 25;
        s ^= s >> 27;
        return s * 2685821657736338717ULL;
    }
};

inline ResultadoSA recozimentoSimulado(const Grafo &g, const ParamsSA &p) {
    auto t0 = Clock::now();
    int n = g.n;
    // grafo em formato compacto (CSR) para acesso rapido
    vector<int> inicio(n + 1, 0), viz;
    vector<int> peso;
    for (int v = 0; v < n; v++) inicio[v + 1] = inicio[v] + (int)g.adj[v].size();
    viz.reserve(inicio[n]);
    peso.reserve(inicio[n]);
    ll maxGrauPond = 0;
    for (int v = 0; v < n; v++) {
        ll gp = 0;
        for (auto [u, w] : g.adj[v]) viz.push_back(u), peso.push_back(w), gp += abs(w);
        maxGrauPond = max(maxGrauPond, gp);
    }
    double escala = g.m > 0 ? (double)g.pesoAbs / (double)g.m : 1.0;  // peso medio |w|

    Xorshift rng(p.semente);
    vector<int8_t> lado(n);
    for (int v = 0; v < n; v++) lado[v] = rng.proximo() & 1;
    vector<int> ganho(n, 0);
    ll corte = 0;
    for (int v = 0; v < n; v++)
        for (int e = inicio[v]; e < inicio[v + 1]; e++) {
            int u = viz[e];
            bool igual = lado[u] == lado[v];
            ganho[v] += igual ? peso[e] : -peso[e];
            if (u > v && !igual) corte += peso[e];
        }

    const int tam = (int)min<ll>(maxGrauPond, 4096) + 1;  // tabela de exp(-k/T) para ganhos negativos k = 1..tam-1
    vector<uint32_t> limiar(tam, 0);
    ResultadoSA r;
    ll melhor = corte, varrMelhor = 0;
    vector<int8_t> melhorLado = lado;

    for (ll s = 0; s < p.varreduras; s++) {
        double frac = p.varreduras > 1 ? (double)s / (double)(p.varreduras - 1) : 1.0;
        double T = p.t0 * pow(p.tf / p.t0, frac) * escala;
        for (int k = 1; k < tam; k++) {
            double pr = exp(-(double)k / T);
            limiar[k] = pr >= 1.0 ? 0xFFFFFFFFu : (uint32_t)(pr * 4294967296.0);
        }
        for (int v = 0; v < n; v++) {
            int gv = ganho[v];
            bool aceita;
            if (gv >= 0) {
                aceita = true;
            } else {
                int k = -gv;
                uint32_t sorteio = (uint32_t)(rng.proximo() >> 32);
                uint32_t lim = k < tam ? limiar[k] : 0;
                aceita = sorteio < lim;
            }
            if (!aceita) continue;
            r.aceitos++;
            corte += gv;
            ganho[v] = -gv;
            lado[v] ^= 1;
            for (int e = inicio[v]; e < inicio[v + 1]; e++) {
                int u = viz[e];
                ganho[u] += (lado[u] == lado[v]) ? 2 * peso[e] : -2 * peso[e];
            }
        }
        r.tentativas += n;
        if (corte > melhor) {
            melhor = corte;
            melhorLado = lado;
            varrMelhor = s + 1;
        }
    }
    // busca local final (a mesma do Trabalho 1) sobre a melhor solucao encontrada
    vector<int> sol(melhorLado.begin(), melhorLado.end());
    buscaLocal(g, sol, ordemPorGrau(g));
    r.lado = sol;
    r.valor = valorCorte(g, sol);
    r.tempo = segundos(t0, Clock::now());
    r.tempoMelhor = p.varreduras > 0 ? r.tempo * (double)varrMelhor / (double)p.varreduras : 0;
    return r;
}
