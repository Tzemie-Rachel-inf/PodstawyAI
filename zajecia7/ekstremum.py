import math
import random
import numpy as np
import sympy as sp
import matplotlib.pyplot as plt
from matplotlib.widgets import Button, RadioButtons, TextBox


def hill_climbing(f, a, b, sign, step):
    x = random.uniform(a, b)
    path = [x]
    while True:
        neighbours = [n for n in (x - step, x + step) if a <= n <= b]
        best = min(neighbours, key=lambda n: sign * f(n))
        if sign * f(best) >= sign * f(x):     # brak lepszego sasiada -> koniec
            return path
        x = best
        path.append(x)


def simulated_annealing(f, a, b, sign, cooling, iterations=1000):
    values = [f(v) for v in np.linspace(a, b, 200)]
    t0 = max(values) - min(values)                   # temperatura poczatkowa ~ zakres wartosci funkcji
    x = random.uniform(a, b)
    path = [x]
    t = t0
    for i in range(iterations):
        width = (b - a) * 0.1 * max(t / t0, 0.05)       # im wyzsza temperatura, tym dalsze skoki
        new_x = min(b, max(a, x + random.uniform(-width, width)))
        delta = sign * (f(new_x) - f(x))                 # < 0 oznacza lepszy stan
        if delta < 0 or (t > 0 and random.random() < math.exp(-delta / t)):
            x = new_x
        path.append(x)

        if cooling == "g":
            t = t * 0.995                                # geometryczna
        else:
            t = max(t0 - t0 * (i + 1) / iterations, 0)   # liniowa
    return path


def run(event=None):
    x = sp.symbols("x")
    f = sp.lambdify(x, sp.sympify(formula_box.text.replace("^", "**")), "math")
    a, b = float(a_box.text), float(b_box.text)
    sign = 1 if kind_radio.value_selected == "minimum" else -1

    if algorithm_radio.value_selected == "hill climbing":
        path = hill_climbing(f, a, b, sign, step=(b - a) / 1000)
    else:
        cooling = "g" if cooling_radio.value_selected == "geometryczne" else "l"
        path = simulated_annealing(f, a, b, sign, cooling)

    # animacja
    ax.clear()
    xs = np.linspace(a, b, 1000)
    ax.plot(xs, [f(v) for v in xs], label="f(x)")
    point, = ax.plot([], [], "ro", label="aktualny x")
    ax.legend()
    every = max(1, len(path) // 200)      # max ok. 200 klatek
    for i, px in enumerate(path):
        if i % every == 0 or i == len(path) - 1:
            point.set_data([px], [f(px)])
            ax.set_title(f"krok {i}: x = {px:.4f}, y = {f(px):.4f}")
            plt.pause(0.02)

    best = min(path, key=lambda v: sign * f(v))
    name = "Minimum" if sign == 1 else "Maksimum"
    ax.plot(best, f(best), "g*", markersize=15, label="wynik")
    ax.set_title(f"{name}: x = {best:.4f}, y = {f(best):.4f}")
    ax.legend()
    plt.draw()


# interfejs: wykres u gory, kontrolki na dole
fig = plt.figure(figsize=(10, 7))
ax = fig.add_axes([0.08, 0.38, 0.88, 0.57])

formula_box = TextBox(fig.add_axes([0.15, 0.27, 0.5, 0.05]), "y = ", initial="x^2 - 10*cos(2*pi*x) + x/5")
a_box = TextBox(fig.add_axes([0.75, 0.27, 0.08, 0.05]), "od ", initial="-5")
b_box = TextBox(fig.add_axes([0.88, 0.27, 0.08, 0.05]), "do ", initial="5")

fig.text(0.08, 0.21, "Ekstremum")
kind_radio = RadioButtons(fig.add_axes([0.08, 0.05, 0.2, 0.15]), ["minimum", "maksimum"])
fig.text(0.32, 0.21, "Algorytm")
algorithm_radio = RadioButtons(fig.add_axes([0.32, 0.05, 0.25, 0.15]), ["hill climbing", "symulowane wyzarzanie"], active=1)
fig.text(0.61, 0.21, "Ochladzanie (wyzarzanie)")
cooling_radio = RadioButtons(fig.add_axes([0.61, 0.05, 0.2, 0.15]), ["geometryczne", "liniowe"])

start_button = Button(fig.add_axes([0.85, 0.08, 0.11, 0.08]), "Start")
start_button.on_clicked(run)

if __name__ == "__main__":
    plt.show()


if __name__ == "__main__":
    main()
