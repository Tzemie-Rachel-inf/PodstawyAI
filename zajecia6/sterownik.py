import math
import numpy as np
import tkinter as tk
import matplotlib.pyplot as plt

NAMES = ["wilgotnosc gleby", "temperatura", "naslonecznienie"]
RANGES = [(0, 100), (0, 40), (0, 100)]     # zakresy wejsc: %, C, %
WEIGHTS = [1.0, 0.6, 0.3]                  # wagi: wilgotnosc > temperatura > naslonecznienie

# Zbiory rozmyte: nazwa -> (srodek, sigma) funkcji Gaussa
INPUT_SETS = [
    {"sucha": (0, 20), "srednia": (50, 20), "mokra": (100, 20)},
    {"zimno": (0, 8), "cieplo": (20, 8), "goraco": (40, 8)},
    {"slabe": (0, 20), "srednie": (50, 20), "mocne": (100, 20)},
]
OUTPUT_SETS = {"malo": (0, 15), "srednio": (50, 15), "duzo": (100, 15)}   # ilosc wody w %

# Reguly: (wilgotnosc, temperatura, naslonecznienie) -> woda, None = cecha bez znaczenia
RULES = [
    (("sucha", "goraco", "mocne"), "duzo"),
    (("sucha", "cieplo", None), "duzo"),
    (("sucha", "zimno", None), "srednio"),
    (("srednia", "goraco", None), "duzo"),
    (("srednia", "cieplo", "mocne"), "srednio"),
    (("srednia", "cieplo", None), "srednio"),
    (("srednia", "zimno", None), "malo"),
    (("mokra", "goraco", "mocne"), "srednio"),
    (("mokra", None, None), "malo"),
]


# Funkcja przynależnosci typu Gaussa
def gauss(x, center, sigma):
    return math.exp(-((x - center) ** 2) / (2 * sigma ** 2))


# 1. Rozmywanie: stopien przynaleznosci kazdej cechy do kazdego zbioru (bez wag)
def fuzzify(inputs):
    result = []
    for i in range(3):
        result.append({name: gauss(inputs[i], c, s)
                       for name, (c, s) in INPUT_SETS[i].items()})
    return result


# 2. Wnioskowanie: sila reguly = iloczyn przynaleznosci warunkow, kazda podniesiona do potegi
def infer(fuzzy):
    strengths = {name: 0 for name in OUTPUT_SETS}
    for conditions, out in RULES:
        strength = 1
        for i in range(3):
            if conditions[i] is not None:
                strength *= fuzzy[i][conditions[i]] ** WEIGHTS[i]
        strengths[out] = max(strengths[out], strength)
    return strengths


# 3. Wyostrzanie: srodek ciezkosci (centroid) sumy zbiorow wyjsciowych obcietych do ich sily
def defuzzify(strengths):
    top = 0
    bottom = 0
    for x in range(101):
        mu = max(min(strengths[name], gauss(x, c, s)) for name, (c, s) in OUTPUT_SETS.items())
        top += x * mu
        bottom += mu
    return top / bottom if bottom > 0 else 0


# Caly sterownik: wejscia [wilgotnosc, temperatura, naslonecznienie] -> ilosc wody (%)
def controller(inputs):
    return defuzzify(infer(fuzzify(inputs)))


# Wykres 3D: jedna cecha ustalona na trzech poziomach, dwie pozostale na osiach
def plot3d():
    f = NAMES.index(fixed.get())
    a, b = [i for i in range(3) if i != f]
    xs = np.linspace(RANGES[a][0], RANGES[a][1], 21)
    ys = np.linspace(RANGES[b][0], RANGES[b][1], 21)
    X, Y = np.meshgrid(xs, ys)

    fig = plt.figure(figsize=(15, 5))
    for k, part in enumerate([0.1, 0.5, 0.9]):
        level = RANGES[f][0] + (RANGES[f][1] - RANGES[f][0]) * part
        Z = np.zeros_like(X)
        for i in range(21):
            for j in range(21):
                v = [0, 0, 0]
                v[f], v[a], v[b] = level, X[i][j], Y[i][j]
                Z[i][j] = controller(v)
        ax = fig.add_subplot(1, 3, k + 1, projection="3d")
        ax.plot_surface(X, Y, Z, cmap="viridis")
        ax.set_xlabel(NAMES[a])
        ax.set_ylabel(NAMES[b])
        ax.set_zlabel("woda (%)")
        ax.set_zlim(0, 100)
        ax.set_title(f"{NAMES[f]} = {level:.0f}")
    plt.show()


def update(_=None):
    value = controller([s.get() for s in sliders])
    result.config(text=f"Ilosc wody: {value:.1f} %")


root = tk.Tk()
root.title("Sterownik nawadniania - logika rozmyta")

# Suwaki wejsc
settings = tk.Frame(root)
settings.pack(padx=10, pady=10)

sliders = []
for i in range(3):
    tk.Label(settings, text=NAMES[i]).grid(row=i, column=0, sticky="w")
    s = tk.Scale(settings, from_=RANGES[i][0], to=RANGES[i][1], orient="horizontal",
                 length=250, command=update)
    s.set((RANGES[i][0] + RANGES[i][1]) / 2)
    s.grid(row=i, column=1)
    sliders.append(s)

result = tk.Label(root, text="", font=("Arial", 14))
result.pack()

# Wykres 3D
bottom = tk.Frame(root)
bottom.pack(padx=10, pady=10)

tk.Label(bottom, text="Stala cecha").grid(row=0, column=0)
fixed = tk.StringVar(value=NAMES[2])
tk.OptionMenu(bottom, fixed, *NAMES).grid(row=0, column=1)
tk.Button(bottom, text="Wykres 3D", command=plot3d).grid(row=0, column=2, padx=5)

update()
root.mainloop()