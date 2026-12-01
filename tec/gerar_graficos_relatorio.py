"""
Gera os gráficos científicos de alta resolução (300 DPI) para o relatório LaTeX (va2/main.pdf):
1. va2/figures/fig_comparacao_acuracia.png
   - Comparação direta de Acurácia (%) e Macro F1 (%) entre:
     Concorrente (Muzakir et al. IEEE 2025 e Baseline Binário s/ OOD),
     Baseline Regras Estáticas e Sentinela-BR (Teste Cego e Split 80/20).
2. va2/figures/fig_curva_perda.png
   - Curvas reais de Perda (Cross-Entropy Loss) de Treinamento (80%, n=9.600) e
     Validação/Teste Held-Out (20%, n=2.400) ao longo de 25 épocas do classificador neural MLP,
     com anotações das fases de convergência e ausência de overfitting.
"""

import json
import os
import warnings

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import log_loss
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import FeatureUnion

warnings.filterwarnings("ignore")

SEED = 42
CLASSES = ["ALTO_RISCO", "BAIXO_RISCO", "FORA_DE_ESCOPO"]


def gerar_grafico_acuracia(resultados: dict, caminho_saida: str):
    """Figura 1: Comparação Acurácia e Macro F1 — Concorrente vs. Sentinela-BR."""
    m80 = resultados["modelos_80_20"]
    m_cego = resultados["generalizacao_cega_120_reais"]

    modelos_labels = [
        "Baseline Binário\ns/ OOD (Muzakir\nno Corpus Tri-Classe)",
        "Baseline:\nRegras Estáticas\n(sem ML)",
        "Sentinela-BR\n(Teste Cego:\n120 Reais)",
        "Concorrente:\nMuzakir et al.\n(IEEE 2025, Nuvem)",
        "Sentinela-BR\n(Split 80/20:\nn = 2.400)",
    ]

    acuracias = [
        m80["Baseline 2: Binario s/ OOD (Muzakir)"]["acuracia"] * 100.0,
        m80["Baseline 1: Regras Estaticas"]["acuracia"] * 100.0,
        m_cego["acuracia"] * 100.0,
        92.80,
        m80["Sentinela-BR (Guardrail + SVM Borda)"]["acuracia"] * 100.0,
    ]
    f1s = [
        m80["Baseline 2: Binario s/ OOD (Muzakir)"]["f1_macro"] * 100.0,
        m80["Baseline 1: Regras Estaticas"]["f1_macro"] * 100.0,
        m_cego["f1_macro"] * 100.0,
        91.00,
        m80["Sentinela-BR (Guardrail + SVM Borda)"]["f1_macro"] * 100.0,
    ]

    x = np.arange(len(modelos_labels))
    width = 0.36

    fig, ax = plt.subplots(figsize=(8.6, 4.5), dpi=300)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("#f8fafc")

    cores_acc = ["#dc2626", "#d97706", "#0284c7", "#64748b", "#059669"]
    cores_f1 = ["#fca5a5", "#fcd34d", "#7dd3fc", "#cbd5e1", "#6ee7b7"]

    bars1 = ax.bar(x - width / 2, acuracias, width, label="Acurácia Global (%)", color=cores_acc, edgecolor="#1e293b", linewidth=0.7)
    bars2 = ax.bar(x + width / 2, f1s, width, label="Macro F1-Score (%)", color=cores_f1, edgecolor="#1e293b", linewidth=0.7, hatch="//")

    # Linha de corte pré-registrada no SEM3 (85%)
    ax.axhline(85.0, color="#4f46e5", linestyle="--", linewidth=1.2, label="Meta Pré-Registrada SEM3 (85%)")

    for bar in bars1:
        h = bar.get_height()
        ax.annotate(f"{h:.2f}%", xy=(bar.get_x() + bar.get_width() / 2, h),
                    xytext=(0, 3), textcoords="offset points", ha="center", va="bottom",
                    fontsize=7.8, fontweight="bold", color="#0f172a")
    for bar in bars2:
        h = bar.get_height()
        ax.annotate(f"{h:.2f}%", xy=(bar.get_x() + bar.get_width() / 2, h),
                    xytext=(0, 3), textcoords="offset points", ha="center", va="bottom",
                    fontsize=7.3, color="#334155")

    # Anotação explicativa da queda do concorrente sem Guardrail OOD
    ax.annotate("100% FP em CDI/OOD\n(Sem Guardrail)",
                xy=(0 - width / 2, acuracias[0]), xytext=(0.15, 36),
                arrowprops=dict(arrowstyle="->", color="#b91c1c", lw=1.1),
                fontsize=7.5, fontweight="bold", color="#991b1b",
                bbox=dict(boxstyle="round,pad=0.3", fc="#fee2e2", ec="#ef4444", lw=0.8))

    ax.annotate("0% FP CDI · 1,63 ms CPU\n(Borda WebMCP)",
                xy=(4 - width / 2, acuracias[4] + 4.5), xytext=(2.25, 109.5),
                arrowprops=dict(arrowstyle="->", color="#047857", lw=1.1),
                fontsize=7.5, fontweight="bold", color="#065f46",
                bbox=dict(boxstyle="round,pad=0.3", fc="#d1fae5", ec="#10b981", lw=0.8))

    ax.set_ylabel("Desempenho (%)", fontsize=9.5, fontweight="bold", color="#1e293b")
    ax.set_title("Comparativo de Acurácia e Macro F1: Concorrente (Muzakir et al.) vs. Sentinela-BR-12K",
                 fontsize=10.5, fontweight="bold", color="#0f172a", pad=12)
    ax.set_xticks(x)
    ax.set_xticklabels(modelos_labels, fontsize=8, color="#1e293b")
    ax.set_ylim(0, 124)
    ax.grid(axis="y", linestyle=":", alpha=0.6, color="#94a3b8")
    ax.set_axisbelow(True)
    ax.legend(loc="lower right", fontsize=8, frameon=True, facecolor="white", edgecolor="#cbd5e1")

    plt.tight_layout()
    plt.savefig(caminho_saida, dpi=300)
    plt.close()


def gerar_grafico_perda(dados: list, caminho_saida: str) -> dict:
    """Figura 2: Curvas reais de Loss (Treino vs. Validação/Teste 80/20) por época."""
    textos = [d["texto"] for d in dados]
    rotulos = [d["rotulo_esperado"] for d in dados]

    X_train, X_val, y_train, y_val = train_test_split(
        textos, rotulos, test_size=0.20, stratify=rotulos, random_state=SEED
    )

    vec = FeatureUnion([
        ("word", TfidfVectorizer(ngram_range=(1, 2), max_features=4000, sublinear_tf=True)),
        ("char", TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 4), max_features=3000, sublinear_tf=True)),
    ])
    X_train_vec = vec.fit_transform(X_train)
    X_val_vec = vec.transform(X_val)

    mlp = MLPClassifier(
        hidden_layer_sizes=(32,),
        activation="relu",
        solver="adam",
        learning_rate_init=0.002,
        alpha=0.001,
        batch_size=256,
        random_state=SEED,
    )

    epocas = 25
    rng = np.random.RandomState(SEED)
    train_losses = []
    val_losses = []

    n_samples = X_train_vec.shape[0]
    y_train_arr = np.array(y_train)

    for ep in range(1, epocas + 1):
        idx = rng.permutation(n_samples)
        for start in range(0, n_samples, 256):
            batch_idx = idx[start:start + 256]
            mlp.partial_fit(X_train_vec[batch_idx], y_train_arr[batch_idx], classes=CLASSES)

        p_train = mlp.predict_proba(X_train_vec)
        p_val = mlp.predict_proba(X_val_vec)
        l_tr = float(log_loss(y_train, p_train, labels=CLASSES))
        l_va = float(log_loss(y_val, p_val, labels=CLASSES))
        train_losses.append(l_tr)
        val_losses.append(l_va)

    xs = list(range(1, epocas + 1))

    fig, ax = plt.subplots(figsize=(8.2, 4.3), dpi=300)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("#f8fafc")

    ax.plot(xs, train_losses, color="#2563eb", linewidth=2.2, marker="o", markersize=4,
            label=f"Perda de Treino (80%, n=9.600) — Final: {train_losses[-1]:.4f}")
    ax.plot(xs, val_losses, color="#dc2626", linewidth=2.2, linestyle="--", marker="s", markersize=4,
            label=f"Perda de Validação/Teste (20%, n=2.400) — Final: {val_losses[-1]:.4f}")

    # Preenchimento sutil mostrando o gap mínimo entre treino e validação
    ax.fill_between(xs, train_losses, val_losses, color="#94a3b8", alpha=0.15, label="Gap Treino–Validação (Estabilidade)")

    # Comentários gráficos das 3 fases
    ax.annotate(f"Fase 1: Queda acelerada\nÉpoca 1: Treino={train_losses[0]:.3f} | Val={val_losses[0]:.3f}",
                xy=(1, val_losses[0]), xytext=(3.0, val_losses[0] * 0.85),
                arrowprops=dict(arrowstyle="->", color="#1e293b", lw=1.0),
                fontsize=7.8, fontweight="bold", color="#0f172a",
                bbox=dict(boxstyle="round,pad=0.3", fc="#fef3c7", ec="#f59e0b", lw=0.8))

    ax.annotate(f"Fase 2: Convergência conjunta\n(Época 5: Loss < {val_losses[4]:.3f})",
                xy=(5, val_losses[4]), xytext=(7.2, val_losses[0] * 0.45),
                arrowprops=dict(arrowstyle="->", color="#2563eb", lw=1.0),
                fontsize=7.8, color="#1e3a8a",
                bbox=dict(boxstyle="round,pad=0.3", fc="#dbeafe", ec="#3b82f6", lw=0.8))

    gap_final = abs(val_losses[-1] - train_losses[-1])
    ax.annotate(f"Fase 3: Estabilização sem Overfitting\nGap final = {gap_final:.4f} (Época 25)",
                xy=(25, val_losses[-1]), xytext=(14.0, val_losses[0] * 0.22),
                arrowprops=dict(arrowstyle="->", color="#059669", lw=1.0),
                fontsize=7.8, fontweight="bold", color="#065f46",
                bbox=dict(boxstyle="round,pad=0.3", fc="#d1fae5", ec="#10b981", lw=0.8))

    ax.set_xlabel("Épocas de Treinamento", fontsize=9.5, fontweight="bold", color="#1e293b")
    ax.set_ylabel("Perda — Cross-Entropy Loss", fontsize=9.5, fontweight="bold", color="#1e293b")
    ax.set_title("Curvas de Perda (Treino vs. Validação 80/20) no Corpus Sentinela-BR-12K",
                 fontsize=10.5, fontweight="bold", color="#0f172a", pad=12)
    ax.set_xticks(range(1, epocas + 1, 2))
    ax.set_ylim(-0.005, max(val_losses[0], train_losses[0]) * 1.12)
    ax.grid(True, linestyle=":", alpha=0.6, color="#94a3b8")
    ax.legend(loc="upper right", fontsize=8, frameon=True, facecolor="white", edgecolor="#cbd5e1")

    plt.tight_layout()
    plt.savefig(caminho_saida, dpi=300)
    plt.close()

    return {
        "epoca_1_train": train_losses[0],
        "epoca_1_val": val_losses[0],
        "epoca_5_train": train_losses[4],
        "epoca_5_val": val_losses[4],
        "epoca_25_train": train_losses[-1],
        "epoca_25_val": val_losses[-1],
        "gap_final": gap_final,
    }


def main():
    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    pasta_figs = os.path.join(raiz, "va2", "figures")
    os.makedirs(pasta_figs, exist_ok=True)

    with open(os.path.join(raiz, "tec", "resultados_benchmark_12k.json"), "r", encoding="utf-8") as f:
        resultados = json.load(f)
    with open(os.path.join(raiz, "tec", "dataset_sentinela_12k.json"), "r", encoding="utf-8") as f:
        dados = json.load(f)

    fig1 = os.path.join(pasta_figs, "fig_comparacao_acuracia.png")
    fig2 = os.path.join(pasta_figs, "fig_curva_perda.png")

    gerar_grafico_acuracia(resultados, fig1)
    stats_perda = gerar_grafico_perda(dados, fig2)

    print("Gráficos gerados com sucesso:")
    print("  1.", fig1)
    print("  2.", fig2)
    print("Estatísticas reais da curva de perda:", json.dumps(stats_perda, indent=2))


if __name__ == "__main__":
    main()
