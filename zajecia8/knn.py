import csv
import random
from collections import Counter

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

DATASETS = [
    ("Iris", "iris.csv"),
    ("Wine", "wine.csv"),
    ("Breast Cancer Wisconsin", "breast_cancer.csv"),   # zbior wybrany: https://archive.ics.uci.edu/dataset/17
]
K_VALUES = [1, 3, 5, 7, 11, 15]
METRICS = ["euklidesowa", "manhattan"]
SEED = 42


def load(path):
    with open(path) as f:
        rows = list(csv.reader(f))[1:]           # pomijamy naglowek
    x = np.array([[float(v) for v in row[:-1]] for row in rows])
    y = np.array([row[-1] for row in rows])
    return x, y


# Losowy podzial 60% / 40%
def split(x, y, train_part=0.6, seed=SEED):
    indices = list(range(len(x)))
    random.Random(seed).shuffle(indices)
    cut = int(len(x) * train_part)
    train, test = indices[:cut], indices[cut:]
    return x[train], y[train], x[test], y[test]


# Normalizacja do [0, 1] - min i max liczone tylko na danych uczacych
def normalize(x_train, x_test):
    low = x_train.min(axis=0)
    width = x_train.max(axis=0) - low
    width[width == 0] = 1                        # stala kolumna -> brak dzielenia przez 0
    return (x_train - low) / width, (x_test - low) / width


def distance(a, b, metric):
    if metric == "euklidesowa":
        return np.sqrt(((a - b) ** 2).sum(axis=1))
    return np.abs(a - b).sum(axis=1)             # manhattan


def predict(x_train, y_train, point, k, metric):
    d = distance(x_train, point, metric)
    nearest = np.argsort(d, kind="stable")[:k]
    votes = Counter(y_train[nearest])
    best = max(votes.values())
    for i in nearest:                            # remis -> wygrywa klasa blizszego sasiada
        if votes[y_train[i]] == best:
            return y_train[i]


def accuracy(x_train, y_train, x_check, y_check, k, metric):
    good = sum(predict(x_train, y_train, p, k, metric) == label
               for p, label in zip(x_check, y_check))
    return 100 * good / len(x_check)


def evaluate(path, normalized=True):
    x, y = load(path)
    x_train, y_train, x_test, y_test = split(x, y)
    if normalized:
        x_train, x_test = normalize(x_train, x_test)
    results = {}
    for metric in METRICS:
        for k in K_VALUES:
            results[(metric, k)] = (accuracy(x_train, y_train, x_train, y_train, k, metric),
                                    accuracy(x_train, y_train, x_test, y_test, k, metric))
    return len(x), x.shape[1], len(set(y)), len(x_train), len(x_test), results


def table_page(pdf, title, info, results, raw_results):
    fig = plt.figure(figsize=(8.27, 11.69))       # A4
    fig.text(0.08, 0.95, title, fontsize=18, weight="bold")
    fig.text(0.08, 0.92, info, fontsize=10)

    header = ["k", "metryka", "uczace [%]", "testowe [%]", "testowe bez\nnormalizacji [%]"]
    cells = [[k, metric, f"{results[(metric, k)][0]:.2f}", f"{results[(metric, k)][1]:.2f}",
              f"{raw_results[(metric, k)][1]:.2f}"]
             for metric in METRICS for k in K_VALUES]
    ax = fig.add_axes([0.08, 0.50, 0.84, 0.40])
    ax.axis("off")
    table = ax.table(cellText=cells, colLabels=header, loc="upper center", cellLoc="center")
    table.auto_set_font_size(False)
    table.set_fontsize(9)
    table.scale(1, 1.5)
    best = max(results, key=lambda key: results[key][1])
    for row, (metric, k) in enumerate([(m, k) for m in METRICS for k in K_VALUES], start=1):
        if (metric, k) == best:
            for col in range(len(header)):
                table[row, col].set_facecolor("#d6f5d6")

    # wykres: dokladnosc testowa w zaleznosci od k
    ax = fig.add_axes([0.12, 0.08, 0.8, 0.33])
    for metric in METRICS:
        ax.plot(K_VALUES, [results[(metric, k)][1] for k in K_VALUES], "o-", label=f"{metric}")
        ax.plot(K_VALUES, [raw_results[(metric, k)][1] for k in K_VALUES], "x--",
                label=f"{metric} (bez normalizacji)")
    ax.set_xlabel("k")
    ax.set_ylabel("poprawnie sklasyfikowane dane testowe [%]")
    ax.set_xticks(K_VALUES)
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8)
    pdf.savefig(fig)
    plt.close(fig)


def summary_page(pdf, summary):
    fig = plt.figure(figsize=(8.27, 11.69))
    fig.text(0.08, 0.95, "kNN - podsumowanie", fontsize=20, weight="bold")
    lines = [
        f"Podzial danych: losowo 60% uczace / 40% testowe (ziarno = {SEED}).",
        "Normalizacja min-max do [0, 1], min i max wyznaczone na zbiorze uczacym.",
        "Metryki: euklidesowa, manhattan. Remis w glosowaniu -> klasa najblizszego sasiada.",
        "Procent poprawnie przyporzadkowanych danych liczony osobno dla zbioru",
        "uczacego (klasyfikowanego przez siebie samego) i testowego.",
        "",
        "Najlepsze wyniki na zbiorze testowym:",
    ]
    for name, (metric, k), (train_acc, test_acc) in summary:
        lines.append(f"  - {name}: k = {k}, {metric} -> testowe {test_acc:.2f}%, uczace {train_acc:.2f}%")
    lines += [
        "",
        "Wnioski:",
        "  - Dla k = 1 zbior uczacy jest zawsze w 100% poprawny (najblizszym sasiadem",
        "    punktu jest on sam), co nie mowi nic o jakosci modelu - liczy sie wynik testowy.",
        "  - Wraz ze wzrostem k dokladnosc na zbiorze uczacym spada, a testowa zwykle",
        "    sie stabilizuje - model mniej dopasowuje sie do szumu.",
        "  - Normalizacja jest kluczowa dla zbioru Wine: atrybut 'proline' (wartosci",
        "    rzedu setek-tysiecy) dominuje odleglosc i bez normalizacji wynik mocno spada.",
        "    Dla Iris atrybuty maja podobne zakresy, wiec roznica jest niewielka.",
        "  - Metryki euklidesowa i manhattan daja zblizone wyniki.",
    ]
    fig.text(0.08, 0.90, "\n".join(lines), fontsize=10, va="top", family="monospace")
    pdf.savefig(fig)
    plt.close(fig)


def main():
    summary = []
    with PdfPages("raport.pdf") as pdf:
        pages = []
        for name, path in DATASETS:
            n, attrs, classes, n_train, n_test, results = evaluate(path)
            raw_results = evaluate(path, normalized=False)[-1]
            info = (f"{n} obiektow, {attrs} atrybutow, {classes} klasy; "
                    f"uczace: {n_train}, testowe: {n_test}")
            pages.append((name, info, results, raw_results))
            best = max(results, key=lambda key: results[key][1])
            summary.append((name, best, results[best]))

            print(f"\n=== {name} ({info}) ===")
            print(f"{'k':>3} {'metryka':>12} {'uczace %':>9} {'testowe %':>10} {'bez norm. %':>12}")
            for metric in METRICS:
                for k in K_VALUES:
                    train_acc, test_acc = results[(metric, k)]
                    print(f"{k:>3} {metric:>12} {train_acc:>9.2f} {test_acc:>10.2f} "
                          f"{raw_results[(metric, k)][1]:>12.2f}")

        summary_page(pdf, summary)
        for page in pages:
            table_page(pdf, *page)
    print("\nZapisano raport.pdf")


if __name__ == "__main__":
    main()
