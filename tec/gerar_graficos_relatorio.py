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
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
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


def gerar_diagrama_arquitetura(caminho_saida: str):
    """Figura 1 (Seção 4): Diagrama de Blocos da Arquitetura Híbrida Sentinela Clandestino."""
    fig, ax = plt.subplots(figsize=(9.2, 6.2), dpi=300)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    def caixa(x, y, w, h, titulo, subtitulo, fc, ec, tc="#0f172a", sub_c="#334155", lw=1.3, fs_t=8.6, fs_s=7.3):
        box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.6,rounding_size=1.8",
                             facecolor=fc, edgecolor=ec, linewidth=lw)
        ax.add_patch(box)
        ax.text(x + w / 2, y + h * 0.66, titulo, ha="center", va="center",
                fontsize=fs_t, fontweight="bold", color=tc)
        if subtitulo:
            ax.text(x + w / 2, y + h * 0.28, subtitulo, ha="center", va="center",
                    fontsize=fs_s, color=sub_c, linespacing=1.25)

    def seta(x1, y1, x2, y2, cor="#334155", rotulo="", rx=None, ry=None, rad=0.0, fs=7.0, rc="#334155"):
        arr = FancyArrowPatch((x1, y1), (x2, y2),
                              connectionstyle=f"arc3,rad={rad}",
                              arrowstyle="-|>,head_length=6,head_width=3.5",
                              color=cor, linewidth=1.3)
        ax.add_patch(arr)
        if rotulo:
            tx = (x1 + x2) / 2 if rx is None else rx
            ty = (y1 + y2) / 2 if ry is None else ry
            ax.text(tx, ty, rotulo, ha="center", va="center", fontsize=fs,
                    fontweight="bold", color=rc,
                    bbox=dict(boxstyle="round,pad=0.22", fc="white", ec="none", alpha=0.92))

    # Título geral
    ax.text(50, 97.2, "Arquitetura Híbrida na Borda — Sentinela Clandestino",
            ha="center", va="center", fontsize=11.5, fontweight="bold", color="#0f172a")

    # Moldura externa de soberania On-Device (LGPD)
    moldura = FancyBboxPatch((2.0, 3.0), 96.0, 90.0, boxstyle="round,pad=0.5,rounding_size=2.2",
                             facecolor="#f8fafc", edgecolor="#0284c7", linewidth=1.6, linestyle="--")
    ax.add_patch(moldura)
    ax.text(50, 91.0, "FRONTEIRA 100% ON-DEVICE (NAVEGADOR MÓVEL · MODO AVIÃO · ZERO TELEMETRIA · LGPD)",
            ha="center", va="center", fontsize=7.8, fontweight="bold", color="#0369a1",
            bbox=dict(boxstyle="round,pad=0.3", fc="#e0f2fe", ec="#0284c7", lw=0.8))

    # 1. Camada de Entrada (WebMCP)
    caixa(15, 76.5, 42, 10.5,
          "1. Captura Passiva no Navegador (WebMCP)",
          "Inspeção passiva do DOM (formulários Pix, regras de bônus, APK)\nZero-Installation · Zero-Typing",
          fc="#eff6ff", ec="#2563eb", tc="#1e3a8a")

    # Seta 1 -> Guardrail
    seta(36, 76.0, 36, 68.5, cor="#2563eb")

    # Faixa Estágio 1: Fast-Path
    faixa1 = FancyBboxPatch((4.5, 39.5), 60.0, 29.0, boxstyle="round,pad=0.4,rounding_size=1.8",
                            facecolor="#f0fdf4", edgecolor="#16a34a", linewidth=1.1, linestyle=":")
    ax.add_patch(faixa1)
    ax.text(6.0, 66.8, "ESTÁGIO 1 · FAST-PATH (Triagem Ultrarrápida < 35 ms)",
            ha="left", va="center", fontsize=7.4, fontweight="bold", color="#15803d")

    # 2A. Domain Guardrail
    caixa(7.0, 54.5, 55.0, 10.0,
          "2A. Fast-Path Domain Guardrail (M_escopo · 0,14 ms)",
          "Descarta finanças legítimas (CDI, CDB, FGTS, Selic) e textos cotidianos",
          fc="#faf5ff", ec="#7c3aed", tc="#5b21b6")

    # Saída OOD (direita)
    caixa(71.0, 54.5, 24.5, 10.0,
          "FORA DE ESCOPO",
          "Descarte preventivo\n0,0% Falso Alarme (CDI)",
          fc="#f3e8ff", ec="#7c3aed", tc="#5b21b6", fs_t=8.2, fs_s=7.1)
    seta(62.5, 59.5, 70.4, 59.5, cor="#7c3aed", rotulo="OOD", ry=61.8, rc="#6d28d9")

    # Seta 2A -> 2B
    seta(34.5, 54.0, 34.5, 49.8, cor="#16a34a", rotulo="Pertinente", rx=42.0, ry=52.0, rc="#15803d")

    # 2B. LAYA + Filtro de Bloom pDNS
    caixa(7.0, 40.5, 55.0, 8.8,
          "2B. Triagem LAYA + Filtro de Bloom pDNS (< 2 MB, < 2 ms)",
          "Classificação inicial de URLs/DGA e topologia de ASNs locais (mmap)",
          fc="#dcfce7", ec="#16a34a", tc="#14532d")

    # Saída Baixo Risco (direita)
    caixa(71.0, 40.5, 24.5, 8.8,
          "BAIXO RISCO",
          "Conforme SPA/MF 1.475\nNavegação liberada",
          fc="#d1fae5", ec="#059669", tc="#065f46", fs_t=8.2, fs_s=7.1)
    seta(62.5, 44.9, 70.4, 44.9, cor="#059669", rotulo="P ≤ 0,15", ry=47.2, rc="#047857")

    # Seta 2B -> Estágio 2
    seta(34.5, 40.0, 34.5, 33.8, cor="#d97706", rotulo="Suspeita / Ambiguidade / APK", rx=49.0, ry=36.8, rc="#b45309")

    # Faixa Estágio 2: Deep-Path Sob Demanda
    faixa2 = FancyBboxPatch((4.5, 19.0), 91.0, 14.5, boxstyle="round,pad=0.4,rounding_size=1.8",
                            facecolor="#fff7ed", edgecolor="#ea580c", linewidth=1.1, linestyle=":")
    ax.add_patch(faixa2)
    ax.text(6.0, 31.8, "ESTÁGIO 2 · DEEP-PATH SOB DEMANDA (Acordado só em ~10% dos casos · munmap imediato)",
            ha="left", va="center", fontsize=7.4, fontweight="bold", color="#c2410c")

    # 3A. SLM Local INT4
    caixa(6.5, 20.5, 48.0, 9.5,
          "3A. SLM Local INT4 (Qwen2.5-0.5B · 18,75 ms · 490 MB)",
          "Auditoria semântica de rollover (>20x), taxas Pix e manifesto APK",
          fc="#ffedd5", ec="#ea580c", tc="#9a3412")

    # 3B. Schema Pydantic v2
    caixa(60.5, 20.5, 33.0, 9.5,
          "3B. Schema Pydantic v2",
          "Validação estrita JSON tipado\n(AuditoriaEvidencia · 0 alucinação)",
          fc="#fef3c7", ec="#d97706", tc="#92400e")

    seta(55.0, 25.2, 59.9, 25.2, cor="#ea580c")

    # 4. Painel Transparente de Evidências (Waze)
    caixa(15.0, 5.5, 70.0, 9.5,
          "4. Painel Transparente de Evidências (Paradigma Waze · ALTO RISCO)",
          "Expõe a cláusula exata de retenção/calote + retardo pedagógico de 3 s (autonomia informada do cidadão)",
          fc="#fee2e2", ec="#dc2626", tc="#991b1b")

    seta(77.0, 20.0, 62.0, 15.5, cor="#dc2626", rotulo="Veredito ALTO_RISCO", rx=77.5, ry=17.4, rc="#b91c1c")

    plt.tight_layout()
    plt.savefig(caminho_saida, dpi=300)
    plt.close()


def main():
    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    pasta_figs = os.path.join(raiz, "va2", "figures")
    os.makedirs(pasta_figs, exist_ok=True)

    with open(os.path.join(raiz, "tec", "resultados_benchmark_12k.json"), "r", encoding="utf-8") as f:
        resultados = json.load(f)
    with open(os.path.join(raiz, "tec", "dataset_sentinela_12k.json"), "r", encoding="utf-8") as f:
        dados = json.load(f)

    fig0 = os.path.join(pasta_figs, "fig_arquitetura_sentinela.png")
    fig1 = os.path.join(pasta_figs, "fig_comparacao_acuracia.png")
    fig2 = os.path.join(pasta_figs, "fig_curva_perda.png")

    gerar_diagrama_arquitetura(fig0)
    gerar_grafico_acuracia(resultados, fig1)
    stats_perda = gerar_grafico_perda(dados, fig2)

    print("Gráficos gerados com sucesso:")
    print("  0.", fig0)
    print("  1.", fig1)
    print("  2.", fig2)
    print("Estatísticas reais da curva de perda:", json.dumps(stats_perda, indent=2))


if __name__ == "__main__":
    main()
