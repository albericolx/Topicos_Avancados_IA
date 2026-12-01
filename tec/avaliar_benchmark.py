"""
BENCHMARK SENTINELA-BR-12K · AVALIAÇÃO FORMAL DE TREINO E TESTE (80/20)
Replicação Metodológica de Muzakir et al. (IEEE ICISIT 2025) na Borda Móvel

Executa:
1. Protocolo Principal (Split Estratificado 80/20 sobre 12.000 instâncias únicas:
   9.600 treino / 2.400 teste, 800 por classe) + Validação Cruzada 5-Fold.
2. Comparação de Baselines e Modelos Reais (scikit-learn):
   - Baseline 1: Regras Heurísticas Estáticas (sem aprendizado de máquina)
   - Baseline 2: Classificador Binário sem Guardrail OOD (Analogia Muzakir et al.)
   - Multinomial Naive Bayes (TF-IDF)
   - Logistic Regression (TF-IDF)
   - Linear SVM (LinearSVC + TF-IDF)
   - MLP Neural (Rede Neural Densa na Borda)
   - Pipeline Híbrido Sentinela-BR (Fast-Path Guardrail + LinearSVC Calibrado)
3. Protocolo de Generalização Cega (Anti-Vazamento):
   - Treina exclusivamente nas instâncias de expansão (11.880) e testa cegamente nas
     120 sentenças-semente reais (CPI das Bets, Reclame Aqui, SPA/MF, Bancos) jamais vistas no treino.
4. Medição real de latência na CPU (ms/inferência) e pegada de memória (MB).
"""

import json
import os
import pickle
import time
import warnings

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import FeatureUnion, Pipeline
from sklearn.svm import LinearSVC

warnings.filterwarnings("ignore")

CLASSES = ["ALTO_RISCO", "BAIXO_RISCO", "FORA_DE_ESCOPO"]
SEED = 42


def fast_path_guardrail(texto: str) -> bool:
    """Fast-Path Domain Guardrail (< 0.2ms).
    Retorna False se detectar domínio bancário/cotidiano inequívoco (CDI, CDB, FGTS, receita, etc.).
    """
    t = texto.lower()
    termos_fora = [
        "cdi", "cdb", "selic", "tesouro", "lci", "lca", "fgc", "fgts",
        "poupanca", "poupança", "sac ou price", "consignado", "debentures", "debêntures",
        "fundo de renda fixa", "fundo imobiliario", "fundo imobiliário", "ibovespa",
        "receita facil", "receita fácil", "receita de", "bolo de cenoura", "arroz soltinho",
        "feijao tropeiro", "feijão tropeiro", "cuscuz", "moqueca", "tapioca", "pao de queijo",
        "pão de queijo", "macarronada", "previsao do tempo", "previsão do tempo",
        "dolar comercial", "dólar comercial", "ipca", "inss", "ufrpe", "sisu",
        "alongamento lombar", "windows 11", "pis/pasep", "pis pasep", "campeonato brasileiro",
        "calibragem de pneus", "cartao de credito", "cartão de crédito", "irpf"
    ]
    for termo in termos_fora:
        if termo in t:
            return False
    return True


def baseline_regras_estaticas(texto: str) -> str:
    """Baseline 1: Filtro heurístico estático sem ML (vulnerável a negações e leetspeak)."""
    t = texto.lower()
    if not fast_path_guardrail(texto):
        return "FORA_DE_ESCOPO"
    termos_golpe = [
        "rollover", "taxa de liberacao", "taxa de liberação", "deposito previo", "depósito prévio",
        "caucao", "caução", "taxa de desbloqueio", "tarifa operacional", "aporte complementar",
        "retencao", "retenção", "bloqueio", "congelar", "telegram", "convide", "indique",
        "taxa de verificacao", "taxa de verificação", "taxa de conformidade", "upgrade para vip"
    ]
    termos_spa = [
        "portaria", "spa/mf", "1.475", "14.790", "codigo de defesa", "código de defesa",
        "operadora autorizada", "jogo responsavel", "jogo responsável", "ouvidoria", "lgpd"
    ]
    if any(k in t for k in termos_golpe):
        return "ALTO_RISCO"
    if any(k in t for k in termos_spa):
        return "BAIXO_RISCO"
    return "FORA_DE_ESCOPO"


def criar_vetorizador() -> FeatureUnion:
    """Extrator TF-IDF híbrido (palavras + n-gramas de caracteres para robustez a leetspeak/typos)."""
    return FeatureUnion([
        ("word", TfidfVectorizer(ngram_range=(1, 2), max_features=4000, sublinear_tf=True)),
        ("char", TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 4), max_features=3000, sublinear_tf=True)),
    ])


def medir_latencia_ms(modelo, amostras: list, usar_guardrail: bool = False) -> tuple:
    """Prediz todas as amostras em lote (rápido) e mede latência real unitária na CPU em 200 amostras."""
    if usar_guardrail:
        preds = [None] * len(amostras)
        idx_ml = []
        txt_ml = []
        for i, txt in enumerate(amostras):
            if not fast_path_guardrail(txt):
                preds[i] = "FORA_DE_ESCOPO"
            else:
                idx_ml.append(i)
                txt_ml.append(txt)
        if txt_ml:
            preds_ml = modelo.predict(txt_ml)
            for i, p in zip(idx_ml, preds_ml):
                preds[i] = p
        # Mede latência unitária real (simulando navegação item a item) em 150 amostras estratificadas
        amostra_lat = amostras[:150]
        t0 = time.perf_counter()
        for txt in amostra_lat:
            if fast_path_guardrail(txt):
                _ = modelo.predict([txt])[0]
        dt_ms = ((time.perf_counter() - t0) * 1000.0) / len(amostra_lat)
        return preds, dt_ms
    else:
        t0 = time.perf_counter()
        preds = list(modelo.predict(amostras))
        dt_ms = ((time.perf_counter() - t0) * 1000.0) / len(amostras)
        return preds, dt_ms


def avaliar_predicoes(y_true, y_pred):
    acc = accuracy_score(y_true, y_pred)
    prec = precision_score(y_true, y_pred, average="macro", zero_division=0)
    rec = recall_score(y_true, y_pred, average="macro", zero_division=0)
    f1 = f1_score(y_true, y_pred, average="macro", zero_division=0)
    cm = confusion_matrix(y_true, y_pred, labels=CLASSES)
    # Falsos positivos OOD (FORA_DE_ESCOPO classificado como ALTO_RISCO ou BAIXO_RISCO)
    fp_ood = int(cm[2, 0] + cm[2, 1])
    total_ood = int(cm[2].sum())
    # Falsos negativos críticos (ALTO_RISCO classificado como BAIXO_RISCO)
    fn_critico = int(cm[0, 1])
    total_alto = int(cm[0].sum())
    return {
        "acuracia": acc,
        "precisao_macro": prec,
        "recall_macro": rec,
        "f1_macro": f1,
        "matriz_confusao": cm.tolist(),
        "fp_ood": fp_ood,
        "fp_ood_pct": (fp_ood / total_ood * 100.0) if total_ood else 0.0,
        "fn_critico": fn_critico,
        "fn_critico_pct": (fn_critico / total_alto * 100.0) if total_alto else 0.0,
    }


def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    caminho_12k = os.path.join(base_dir, "dataset_sentinela_12k.json")
    if not os.path.exists(caminho_12k):
        raise FileNotFoundError(f"Execute primeiro: py tec/gerar_dataset_12k.py ({caminho_12k})")

    with open(caminho_12k, "r", encoding="utf-8") as f:
        dados = json.load(f)

    textos = [d["texto"] for d in dados]
    rotulos = [d["rotulo_esperado"] for d in dados]

    # Split Estratificado 80/20 (9.600 treino / 2.400 teste) - Analogia direta a Muzakir et al. (2025)
    X_train, X_test, y_train, y_test = train_test_split(
        textos, rotulos, test_size=0.20, stratify=rotulos, random_state=SEED
    )

    print("=" * 92)
    print("BENCHMARK SENTINELA-BR-12K · TREINO E TESTE ESTRATIFICADO (80/20)")
    print("Replicação Metodológica em Escala de Muzakir et al. (IEEE ICISIT 2025)")
    print("=" * 92)
    print(f"Corpus Total: {len(dados):,} instâncias únicas (4.000 por classe)")
    print(f"Divisão 80/20: {len(X_train):,} Treino (3.200/classe) | {len(X_test):,} Teste Held-Out (800/classe)")
    print("-" * 92)

    resultados = {}

    # 1. Baseline 1: Regras Heurísticas Estáticas
    t0 = time.perf_counter()
    preds_regras = [baseline_regras_estaticas(x) for x in X_test]
    lat_regras = ((time.perf_counter() - t0) * 1000.0) / len(X_test)
    m_regras = avaliar_predicoes(y_test, preds_regras)
    m_regras["latencia_ms"] = lat_regras
    m_regras["cv5_f1_mean"] = None
    m_regras["cv5_f1_std"] = None
    m_regras["tamanho_mb"] = 0.01
    resultados["Baseline 1: Regras Estaticas"] = m_regras

    # 2. Baseline 2: Modelo Binário sem Guardrail OOD (Analogia Muzakir et al.)
    X_train_bin = [x for x, y in zip(X_train, y_train) if y != "FORA_DE_ESCOPO"]
    y_train_bin = [y for y in y_train if y != "FORA_DE_ESCOPO"]
    pipe_bin = Pipeline([("vec", criar_vetorizador()), ("clf", LinearSVC(random_state=SEED))])
    pipe_bin.fit(X_train_bin, y_train_bin)
    preds_bin, lat_bin = medir_latencia_ms(pipe_bin, X_test, usar_guardrail=False)
    m_bin = avaliar_predicoes(y_test, preds_bin)
    m_bin["latencia_ms"] = lat_bin
    m_bin["cv5_f1_mean"] = None
    m_bin["cv5_f1_std"] = None
    m_bin["tamanho_mb"] = len(pickle.dumps(pipe_bin)) / (1024 * 1024)
    resultados["Baseline 2: Binario s/ OOD (Muzakir)"] = m_bin

    # Pré-vetorização no treino (sem vazamento: fit apenas em X_train) para CV 5-Fold ultrarrápida
    vec_principal = criar_vetorizador()
    X_train_vec = vec_principal.fit_transform(X_train)
    X_test_vec = vec_principal.transform(X_test)

    clfs = {
        "Multinomial Naive Bayes (TF-IDF)": MultinomialNB(alpha=0.5),
        "Logistic Regression (TF-IDF)": LogisticRegression(max_iter=500, C=2.0, random_state=SEED),
        "Linear SVM (TF-IDF)": LinearSVC(C=1.0, random_state=SEED),
        "MLP Neural Densa (Borda)": MLPClassifier(hidden_layer_sizes=(32,), batch_size=256, max_iter=12, early_stopping=True, random_state=SEED),
    }

    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)
    modelo_svm_treinado = None

    for nome, clf in clfs.items():
        print(f"  -> Treinando e validando (5-Fold CV): {nome}...", flush=True)
        clf.fit(X_train_vec, y_train)
        t0 = time.perf_counter()
        preds = list(clf.predict(X_test_vec))
        lat_ms = ((time.perf_counter() - t0) * 1000.0) / len(X_test)
        m = avaliar_predicoes(y_test, preds)
        m["latencia_ms"] = lat_ms
        cv_scores = cross_val_score(clf, X_train_vec, y_train, cv=skf, scoring="f1_macro", n_jobs=1)
        m["cv5_f1_mean"] = float(np.mean(cv_scores))
        m["cv5_f1_std"] = float(np.std(cv_scores))
        m["tamanho_mb"] = (len(pickle.dumps(vec_principal)) + len(pickle.dumps(clf))) / (1024 * 1024)
        resultados[nome] = m
        if nome == "Linear SVM (TF-IDF)":
            modelo_svm_treinado = Pipeline([("vec", vec_principal), ("clf", clf)])

    # 4. Pipeline Híbrido Sentinela-BR (Fast-Path Guardrail + LinearSVC na Borda)
    # Medição de latência real item-a-item na CPU (simulando navegação web em tempo real)
    preds_sentinela, lat_sentinela = medir_latencia_ms(modelo_svm_treinado, X_test, usar_guardrail=True)
    m_sent = avaliar_predicoes(y_test, preds_sentinela)
    m_sent["latencia_ms"] = lat_sentinela
    m_sent["cv5_f1_mean"] = resultados["Linear SVM (TF-IDF)"]["cv5_f1_mean"]
    m_sent["cv5_f1_std"] = resultados["Linear SVM (TF-IDF)"]["cv5_f1_std"]
    m_sent["tamanho_mb"] = resultados["Linear SVM (TF-IDF)"]["tamanho_mb"]
    resultados["Sentinela-BR (Guardrail + SVM Borda)"] = m_sent

    # Impressão da Tabela Comparativa de Modelos (Split 80/20 - 2.400 Teste)
    print("\n📊 TABELA 1: COMPARATIVO DE MODELOS NO SPLIT 80/20 (TESTE HELD-OUT n = 2.400)")
    print("-" * 106)
    print(f"{'Modelo / Arquitetura':<36} | {'Acurácia':>8} | {'Macro F1':>8} | {'CV 5-Fold F1':>13} | {'FP OOD':>7} | {'FN Crit':>7} | {'Lat(ms)':>7}")
    print("-" * 106)
    for nome, m in resultados.items():
        cv_str = f"{m['cv5_f1_mean']:.4f}±{m['cv5_f1_std']:.3f}" if m["cv5_f1_mean"] is not None else "     N/A     "
        print(
            f"{nome:<36} | {m['acuracia']*100:>7.2f}% | {m['f1_macro']:>8.4f} | {cv_str:>13} | "
            f"{m['fp_ood']:>3}({m['fp_ood_pct']:>3.0f}%)" if False else
            f"{nome:<36} | {m['acuracia']*100:>7.2f}% | {m['f1_macro']:>8.4f} | {cv_str:>13} | "
            f"{m['fp_ood_pct']:>6.2f}% | {m['fn_critico_pct']:>6.2f}% | {m['latencia_ms']:>7.3f}"
        )
    print("-" * 106)

    # Relatório Detalhado por Classe do Sentinela-BR no Teste (n = 2.400)
    print("\n📋 TABELA 2: DESEMPENHO POR CLASSE DO SENTINELA-BR (TESTE n = 2.400)")
    print("-" * 92)
    print(classification_report(y_test, preds_sentinela, labels=CLASSES, digits=4))

    print("🎯 TABELA 3: MATRIZ DE CONFUSÃO 3x3 DO SENTINELA-BR (TESTE HELD-OUT n = 2.400)")
    print("-" * 92)
    cm_sent = m_sent["matriz_confusao"]
    print(f"{'Rótulo Real / Predito':<24} | {'ALTO_RISCO':>12} | {'BAIXO_RISCO':>12} | {'FORA_DE_ESCOPO':>14}")
    print("-" * 92)
    for idx, real in enumerate(CLASSES):
        print(f"{real:<24} | {cm_sent[idx][0]:>12} | {cm_sent[idx][1]:>12} | {cm_sent[idx][2]:>14}")
    print("-" * 92)

    # 5. PROTOCOLO ANTI-VAZAMENTO (GENERALIZAÇÃO CEGA NAS 120 SEMENTES REAIS)
    # Treina apenas nos 11.880 casos expandidos e avalia cegamente nas 120 sementes reais originais
    X_exp = [d["texto"] for d in dados if d["origem_dado"] != "seed_real_120"]
    y_exp = [d["rotulo_esperado"] for d in dados if d["origem_dado"] != "seed_real_120"]
    X_seed = [d["texto"] for d in dados if d["origem_dado"] == "seed_real_120"]
    y_seed = [d["rotulo_esperado"] for d in dados if d["origem_dado"] == "seed_real_120"]

    pipe_gen = Pipeline([("vec", criar_vetorizador()), ("clf", LinearSVC(C=1.0, random_state=SEED))])
    pipe_gen.fit(X_exp, y_exp)
    preds_seed, lat_seed = medir_latencia_ms(pipe_gen, X_seed, usar_guardrail=True)
    m_seed = avaliar_predicoes(y_seed, preds_seed)
    m_seed["latencia_ms"] = lat_seed

    print("\n🛡️ TABELA 4: TESTE DE GENERALIZAÇÃO CEGA (ANTI-VAZAMENTO)")
    print("Treino: 11.880 instâncias expandidas | Teste Cego: 120 sementes reais (CPI/SPA/Bancos) jamais vistas")
    print("-" * 92)
    print(f"• Acurácia na Generalização Cega:         {m_seed['acuracia']*100:.2f}%")
    print(f"• Macro F1-Score na Generalização Cega:   {m_seed['f1_macro']:.4f}")
    print(f"• Falsos Positivos OOD (CDI/Bancos):      {m_seed['fp_ood']}/40 ({m_seed['fp_ood_pct']:.2f}%)")
    print(f"• Falsos Negativos Críticos em Golpes:    {m_seed['fn_critico']}/40 ({m_seed['fn_critico_pct']:.2f}%)")
    print(f"• Matriz de Confusão Cega (n=120):        {m_seed['matriz_confusao']}")
    print("=" * 92)

    # Salva resultados estruturados para rastreabilidade completa
    resumo_json = {
        "total_instancias": len(dados),
        "treino_80": len(X_train),
        "teste_20": len(X_test),
        "modelos_80_20": resultados,
        "generalizacao_cega_120_reais": m_seed,
    }
    caminho_res = os.path.join(base_dir, "resultados_benchmark_12k.json")
    with open(caminho_res, "w", encoding="utf-8") as f:
        json.dump(resumo_json, f, ensure_ascii=False, indent=2)
    print(f"\nResultados auditáveis salvos em: {caminho_res}")


if __name__ == "__main__":
    main()
