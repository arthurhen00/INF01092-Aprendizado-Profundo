#!/usr/bin/env python3
"""Gera as figuras do artigo a partir dos CSVs de `trabalho_final_v4`.

Usa os mesmos nomes de abordagens das tabelas do artigo e cores fixas por abordagem.
Não executa inferências: lê somente os resultados agregados e, para a Figura 9,
os CSVs produzidos por `analise_cobertura_pareada.py`.

Uso:
    python figuras_artigo.py [pasta trabalho_final_v4] [pasta de saída]
"""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import Normalize
from matplotlib.ticker import FuncFormatter, MultipleLocator

HERE = Path(__file__).parent
RESULTS = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "out/results/trabalho_final_v4"
OUTPUT = Path(sys.argv[2]) if len(sys.argv) > 2 else HERE.parent / "paper/figs"
TARGET_ERROR = 0.02

METHOD_LABELS = {
    "base": "Modelo base",
    "temperature_scaling": "Temperature scaling",
    "mc_dropout": "MC Dropout",
    "ensemble": "Ensemble",
    "augmix_ce": "AugMix-CE",
}
METHOD_COLORS = {
    "base": "#4C72B0",
    "temperature_scaling": "#8C8C8C",
    "mc_dropout": "#937860",
    "ensemble": "#C44E52",
    "augmix_ce": "#55A868",
}
METHOD_MARKERS = {"base": "o", "temperature_scaling": "s", "mc_dropout": "^",
                  "ensemble": "D", "augmix_ce": "v"}
SOURCE_LABELS = {"cifar100": "CIFAR-100", "svhn": "SVHN"}
CORRUPTION_LABELS = {
    "gaussian_noise": "Ruído gaussiano", "shot_noise": "Ruído de disparo",
    "impulse_noise": "Ruído de impulso", "defocus_blur": "Desfoque de foco",
    "glass_blur": "Desfoque de vidro", "motion_blur": "Desfoque de movimento",
    "zoom_blur": "Desfoque de zoom", "snow": "Neve", "frost": "Geada", "fog": "Neblina",
    "brightness": "Brilho", "contrast": "Contraste",
    "elastic_transform": "Transformação elástica", "pixelate": "Pixelização",
    "jpeg_compression": "Compressão JPEG",
}
HISTORY_LABELS = {
    "base": "Modelo base", "mc_dropout": "Rede com dropout", "augmix_ce": "AugMix-CE",
    "member_2": "Membro 2 do ensemble", "member_3": "Membro 3 do ensemble",
}
SEVERITY_TICKS = ([0, 1, 2, 3, 4, 5], ["Limpo", "1", "2", "3", "4", "5"])

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10, "axes.grid": True, "grid.alpha": 0.25,
    "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False,
})
decimal_comma = FuncFormatter(lambda value, _: f"{value:g}".replace(".", ","))


def save(figure, name):
    OUTPUT.mkdir(parents=True, exist_ok=True)
    figure.savefig(OUTPUT / name, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(figure)
    print(f"Figura salva: {OUTPUT / name}")


def plot_by_severity(table, metric, axis, scale=100):
    """Média entre seeds por severidade; a faixa sombreada é o desvio padrão amostral."""
    for method, label in METHOD_LABELS.items():
        stats = (table[table.method == method].groupby("severity")[metric]
                 .agg(["mean", "std"]).sort_index() * scale)
        x = stats.index.to_numpy()
        axis.plot(x, stats["mean"], marker=METHOD_MARKERS[method], markersize=4,
                  color=METHOD_COLORS[method], label=label)
        axis.fill_between(x, stats["mean"] - stats["std"], stats["mean"] + stats["std"],
                          color=METHOD_COLORS[method], alpha=0.12, linewidth=0)
    axis.set_xticks(*SEVERITY_TICKS)
    axis.yaxis.set_major_formatter(decimal_comma)


def figure_selective_error_and_coverage():
    table = pd.read_csv(RESULTS / "id_by_seed.csv")
    figure, axes = plt.subplots(1, 2, figsize=(11, 3.8))
    plot_by_severity(table, "selective_error", axes[0])
    axes[0].axhline(100 * TARGET_ERROR, color="black", linestyle="--", linewidth=1, label="Meta de 2%")
    axes[0].set_yscale("log")
    axes[0].set_yticks([1, 2, 5, 10, 20, 40])
    axes[0].yaxis.set_major_formatter(decimal_comma)
    axes[0].yaxis.set_minor_formatter(FuncFormatter(lambda *_: ""))
    axes[0].set(xlabel="Severidade", ylabel="Erro entre aceitos (%)")
    plot_by_severity(table, "coverage", axes[1])
    axes[1].set(xlabel="Severidade", ylabel="Cobertura (%)", ylim=(0, 100))
    axes[0].legend(fontsize=8, loc="upper left")
    figure.tight_layout()
    save(figure, "01_selective_error_and_coverage.png")


def figure_ood_acceptance():
    table = pd.read_csv(RESULTS / "ood_results.csv")
    stats = table.groupby(["method", "source"]).ood_acceptance.agg(["mean", "std"]) * 100
    figure, axis = plt.subplots(figsize=(8.5, 3.6))
    width = 0.38
    x = np.arange(len(METHOD_LABELS))
    for offset, (source, label), hatch in zip([-width / 2, width / 2], SOURCE_LABELS.items(), ["", "//"]):
        values = stats.xs(source, level="source").reindex(list(METHOD_LABELS))
        axis.bar(x + offset, values["mean"], width, yerr=values["std"], capsize=3, label=label,
                 color=[METHOD_COLORS[m] for m in METHOD_LABELS], edgecolor="white", hatch=hatch,
                 alpha=1.0 if source == "cifar100" else 0.6)
    axis.set_xticks(x, list(METHOD_LABELS.values()))
    axis.set(ylabel="Imagens OOD aceitas (%)")
    axis.grid(axis="x", visible=False)
    # Legenda neutra: a cor identifica a abordagem; o preenchimento, o conjunto OOD.
    handles = [plt.Rectangle((0, 0), 1, 1, facecolor="#555555", edgecolor="white", hatch=hatch,
                             alpha=alpha) for hatch, alpha in [("", 1.0), ("//", 0.6)]]
    axis.legend(handles, list(SOURCE_LABELS.values()), fontsize=8, ncol=2,
                loc="lower center", bbox_to_anchor=(0.5, 1.0))
    figure.tight_layout()
    save(figure, "04_ood_acceptance.png")


def figure_mixtures():
    table = pd.read_csv(RESULTS / "mixed_results.csv")
    for mixture in ["80_10_10"]:
        figure, axis = plt.subplots(figsize=(7.5, 3.6))
        plot_by_severity(table[table.mixture == mixture], "failure_among_accepted", axis)
        axis.set(xlabel="Severidade da parcela ID", ylabel="Falhas entre aceitos (%)")
        axis.legend(fontsize=8)
        figure.tight_layout()
        save(figure, f"05_mixture_{mixture}.png")


def figure_violation_heatmap():
    table = pd.read_csv(RESULTS / "id_results.csv")
    table = table[table.severity > 0].copy()
    table["violation_pp"] = 100 * np.maximum(table.accepted_errors / table.accepted_count - TARGET_ERROR, 0)
    methods = ["base", "ensemble", "augmix_ce"]
    matrices = [table[table.method == m].pivot_table(index="corruption", columns="severity",
                                                     values="violation_pp", aggfunc="mean")
                .reindex(index=list(CORRUPTION_LABELS), columns=range(1, 6)).to_numpy() for m in methods]
    limit = max(5.0, 5 * np.ceil(max(m.max() for m in matrices) / 5))
    norm = Normalize(vmin=0, vmax=limit)
    with plt.rc_context({"axes.grid": False}):
        figure, axes = plt.subplots(1, 3, figsize=(9.2, 6.0), sharey=True, layout="constrained")
        for axis, method, matrix in zip(axes, methods, matrices):
            heatmap = axis.imshow(matrix, cmap="magma", norm=norm, aspect="auto", interpolation="nearest")
            for (row, column), value in np.ndenumerate(matrix):
                axis.text(column, row, f"{value:.1f}".replace(".", ","), ha="center", va="center",
                          fontsize=6.5, color="white" if value < 0.55 * limit else "black")
            axis.set_title(METHOD_LABELS[method], pad=8)
            axis.set_xlabel("Severidade")
            axis.set_xticks(range(5), range(1, 6))
            axis.set_yticks(range(len(CORRUPTION_LABELS)), list(CORRUPTION_LABELS.values()))
            axis.tick_params(length=0)
            for spine in axis.spines.values():
                spine.set_visible(False)
        colorbar = figure.colorbar(heatmap, ax=list(axes), fraction=0.03, pad=0.02)
        colorbar.set_label("Violação da meta (p.p.)")
        colorbar.locator = MultipleLocator(10)
        colorbar.update_ticks()
        save(figure, "06_violation_base_ensemble_augmix.png")


def figure_training(seed=11):
    figure, axis = plt.subplots(figsize=(8.5, 3.6))
    for model, label in HISTORY_LABELS.items():
        history = pd.read_csv(RESULTS / f"seed_{seed}/models/history_{model}.csv")
        axis.plot(history.epoch, history.validation_accuracy * 100, linewidth=1.2, label=label)
    axis.set(xlabel="Época", ylabel="Acurácia de validação (%)")
    axis.yaxis.set_major_formatter(decimal_comma)
    axis.legend(fontsize=8)
    figure.tight_layout()
    save(figure, f"08_training_seed_{seed}.png")


if __name__ == "__main__":
    figure_selective_error_and_coverage()
    figure_ood_acceptance()
    figure_mixtures()
    figure_violation_heatmap()
    figure_training()
