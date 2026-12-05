// Corte Maximo - Trabalho 3: metaheuristica (Recozimento Simulado). Interface de linha de comando.
// Compilar:  g++ -std=c++17 -O2 -o meta meta.cpp
// Usar:      ./meta                       (menu com as instancias)
//            ./meta <instancia> [saida] [opcoes]    (ver README.md)
#include <filesystem>
#include <iomanip>

#include "grafo.hpp"
#include "heuristica_t1.hpp"
#include "recozimento.hpp"
namespace fs = std::filesystem;

// Melhor valor conhecido de uma instancia (arquivo referencias_t3.csv: instancia,valor,fonte). Devolve false se nao houver.
static bool lerReferencia(const string &nome, ll &valor, string &fonte) {
    ifstream in("referencias_t3.csv");
    string linha;
    while (getline(in, linha)) {
        stringstream ss(linha);
        string a, b, c;
        getline(ss, a, ',');
        getline(ss, b, ',');
        getline(ss, c, ',');
        if (a == nome && !b.empty()) {
            valor = atoll(b.c_str());
            fonte = c;
            return true;
        }
    }
    return false;
}

int main(int argc, char **argv) {
    string instancia, saida, csv;
    int execucoes = 10;
    ParamsSA p;
    bool temRef = false;
    ll ref = 0;
    string fonteRef;
    vector<string> pos;
    for (int i = 1; i < argc; i++) {
        string a = argv[i];
        auto prox = [&]() -> string { return i + 1 < argc ? argv[++i] : ""; };
        if (a == "--execucoes") execucoes = atoi(prox().c_str());
        else if (a == "--varreduras") p.varreduras = atoll(prox().c_str());
        else if (a == "--t0") p.t0 = atof(prox().c_str());
        else if (a == "--tf") p.tf = atof(prox().c_str());
        else if (a == "--semente") p.semente = atoll(prox().c_str());
        else if (a == "--csv") csv = prox();
        else if (a == "--ref") temRef = true, ref = atoll(prox().c_str()), fonteRef = "informado";
        else pos.push_back(a);
    }
    if (execucoes < 1 || p.varreduras < 1 || p.t0 <= p.tf || p.tf <= 0) {
        cerr << "Parametros invalidos (execucoes>=1, varreduras>=1, t0>tf>0)\n";
        return 1;
    }
    if (!pos.empty()) instancia = pos[0];
    if (pos.size() > 1) saida = pos[1];
    if (instancia.empty()) {
        vector<string> arquivos;
        for (const char *pasta : {"instancias_longas", "instancias_t1"})
            if (fs::exists(pasta))
                for (auto &e : fs::directory_iterator(pasta))
                    if (e.is_regular_file()) arquivos.push_back(e.path().string());
        sort(arquivos.begin(), arquivos.end());
        if (arquivos.empty()) {
            cerr << "Uso: " << argv[0] << " <instancia> [saida] [opcoes]\n";
            return 1;
        }
        cout << "Instancias disponiveis:\n";
        for (size_t i = 0; i < arquivos.size(); i++) cout << "  [" << i + 1 << "] " << arquivos[i] << "\n";
        cout << "Escolha o numero: ";
        size_t k;
        if (!(cin >> k) || k < 1 || k > arquivos.size()) {
            cerr << "Escolha invalida\n";
            return 1;
        }
        instancia = arquivos[k - 1];
    }
    Grafo g;
    if (!lerGrafo(instancia, g)) {
        cerr << "Nao foi possivel ler a instancia '" << instancia << "'\n";
        return 1;
    }
    string nome = fs::path(instancia).filename().string();
    if (!temRef) temRef = lerReferencia(nome, ref, fonteRef);

    ostringstream r;
    r << fixed << setprecision(3);
    r << "Instancia: " << instancia << "\nn=" << g.n << " m=" << g.m << "\n";
    r << "Recozimento Simulado: T0=" << p.t0 << " Tf=" << p.tf << " varreduras=" << p.varreduras << " execucoes=" << execucoes
      << " sementes=" << p.semente << ".." << p.semente + execucoes - 1 << "\n\n";
    r << "exec  semente  valor   tempo(s)  tempo ate o melhor(s)\n";

    vector<ll> valores;
    vector<double> tempos;
    ll melhor = LLONG_MIN;
    vector<int> ladoMelhor;
    for (int e = 0; e < execucoes; e++) {
        ParamsSA q = p;
        q.semente = p.semente + e;
        ResultadoSA s = recozimentoSimulado(g, q);
        valores.push_back(s.valor);
        tempos.push_back(s.tempo);
        r << setw(4) << e + 1 << setw(9) << q.semente << setw(8) << s.valor << setw(11) << s.tempo << setw(14) << s.tempoMelhor << "\n";
        if (s.valor > melhor) melhor = s.valor, ladoMelhor = s.lado;
        cerr << "  [" << nome << "] execucao " << e + 1 << "/" << execucoes << ": " << s.valor << "\n";
    }
    double media = 0, tmedio = 0;
    for (size_t i = 0; i < valores.size(); i++) media += valores[i], tmedio += tempos[i];
    media /= execucoes, tmedio /= execucoes;
    double var = 0;
    for (ll v : valores) var += (v - media) * (v - media);
    double desvio = execucoes > 1 ? sqrt(var / (execucoes - 1)) : 0;
    ll pior = *min_element(valores.begin(), valores.end());
    int vezes = (int)count(valores.begin(), valores.end(), melhor);
    ll conferido = valorCorte(g, ladoMelhor);

    r << "\nMelhor valor: " << melhor << "\nMedia dos melhores valores: " << media << " (desvio padrao " << desvio << ", pior " << pior << ")\n";
    r << "Tempo medio por execucao: " << tmedio << " s\nExecucoes que atingiram o melhor valor: " << vezes << " de " << execucoes << "\n";
    double gapMelhor = 0, gapMedia = 0;
    if (temRef) {
        gapMelhor = 100.0 * (ref - melhor) / ref;
        gapMedia = 100.0 * (ref - media) / ref;
        r << "Melhor valor conhecido: " << ref << " (" << fonteRef << ")\n";
        r << "Afastamento da melhor solucao: " << gapMelhor << " %   Afastamento da media: " << gapMedia << " %\n";
    }
    r << "Conferencia: valor recalculado da melhor particao = " << conferido << (conferido == melhor ? " (OK)\n" : " (FALHA)\n");
    string compacta = "\nParticao da melhor solucao (lado de cada vertice, 1..n):\n";
    for (size_t i = 0; i < ladoMelhor.size(); i++) {
        compacta += char('0' + ladoMelhor[i]);
        if ((i + 1) % 100 == 0 || i + 1 == ladoMelhor.size()) compacta += '\n';
    }
    cout << r.str() << compacta;
    if (saida.empty()) {
        fs::create_directories("resultados_t3");
        saida = "resultados_t3/" + nome + ".txt";
    }
    {
        ofstream f(saida);
        f << r.str() << "\nParticao (vertice: lado):\n";
        for (int v = 0; v < g.n; v++) f << v + 1 << ' ' << ladoMelhor[v] << '\n';
    }
    cout << "Relatorio e solucao salvos em " << saida << endl;
    if (!csv.empty()) {
        bool novo = !fs::exists(csv) || fs::file_size(csv) == 0;
        ofstream f(csv, ios::app);
        if (novo) f << "instancia,n,m,varreduras,t0,tf,execucoes,melhor,media,desvio,pior,tempo_medio,vezes_melhor,ref,gap_melhor,gap_media,valores\n";
        f << setprecision(6) << nome << ',' << g.n << ',' << g.m << ',' << p.varreduras << ',' << p.t0 << ',' << p.tf << ',' << execucoes << ',' << melhor
          << ',' << media << ',' << desvio << ',' << pior << ',' << tmedio << ',' << vezes << ',';
        if (temRef) f << ref << ',' << gapMelhor << ',' << gapMedia << ',';
        else f << ",,,";
        for (size_t i = 0; i < valores.size(); i++) f << valores[i] << (i + 1 < valores.size() ? ";" : "");
        f << '\n';
    }
    return conferido == melhor ? 0 : 2;
}
