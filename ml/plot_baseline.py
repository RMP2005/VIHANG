"""Render learning curves and a confusion matrix from a recorded training run."""

import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("metrics", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()

    metrics = json.loads(args.metrics.read_text())
    history = metrics["history"]
    test = metrics["test"]
    names = [row["common_name"] for row in test["per_class"]]
    args.output.mkdir(parents=True, exist_ok=True)

    figure, (loss, validation) = plt.subplots(1, 2, figsize=(10, 4), layout="constrained")
    epochs = [row["epoch"] for row in history]
    loss.plot(epochs, [row["train_loss"] for row in history], label="Train", color="#245843")
    loss.plot(epochs, [row["validation_loss"] for row in history], label="Validation", color="#a84f23")
    loss.set(xlabel="Epoch", ylabel="Cross-entropy", title="Training and validation loss")
    loss.legend(frameon=False)
    validation.plot(epochs, [row["validation_macro_f1"] for row in history], color="#245843")
    validation.axvline(metrics["selected_epoch"], color="#a84f23", linestyle="--", label="Selected checkpoint")
    validation.set(xlabel="Epoch", ylabel="Macro-F1", ylim=(0, 1), title="Validation macro-F1")
    validation.legend(frameon=False)
    for axis in (loss, validation):
        axis.xaxis.set_major_locator(MaxNLocator(integer=True, nbins=7))
    figure.savefig(args.output / "learning-curves.png", dpi=180)
    plt.close(figure)

    figure, axis = plt.subplots(figsize=(11, 10), layout="constrained")
    matrix = test["confusion_matrix"]
    colors = axis.imshow(matrix, cmap="Greens", interpolation="nearest")
    for y, row in enumerate(matrix):
        for x, count in enumerate(row):
            if count:
                axis.text(x, y, str(count), ha="center", va="center", fontsize=7,
                          color="white" if count > colors.norm.vmax * .55 else "#18221b")
    axis.set(xlabel="Predicted species", ylabel="Source species", title="Held-out photo confusion matrix")
    axis.set_xticks(range(len(names)), names, rotation=55, ha="right", fontsize=8)
    axis.set_yticks(range(len(names)), names, fontsize=8)
    figure.colorbar(colors, ax=axis, label="Photos", shrink=.7)
    figure.savefig(args.output / "confusion-matrix.png", dpi=180)
    plt.close(figure)


if __name__ == "__main__":
    main()
