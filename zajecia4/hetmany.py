import random

N = 8                    # rozmiar planszy
POPULATION_SIZE = 100    # rozmiar populacji
MAX_ITERATIONS = 10000   # limit iteracji
CROSSOVER_RATE = 0.5     # % populacji do krzyzowania
MUTATION_RATE = 0.3      # % populacji do mutacji


# Osobnik: lista N liczb, individual[wiersz] = kolumna hetmana
def random_individual():
    return [random.randint(0, N - 1) for _ in range(N)]


# Ocena: liczba par atakujacych sie hetmanow (0 = rozwiazanie)
def fitness(individual):
    attacks = 0
    for i in range(N):
        for j in range(i + 1, N):
            if individual[i] == individual[j] or abs(individual[i] - individual[j]) == j - i:
                attacks += 1
    return attacks


# Krzyzowanie: losowy punkt ciecia, zamiana koncowek
def crossover(a, b):
    point = random.randint(1, N - 1)
    return a[:point] + b[point:], b[:point] + a[point:]


# Mutacja: losowy wiersz dostaje losowa kolumne
def mutate(individual):
    child = individual[:]
    child[random.randint(0, N - 1)] = random.randint(0, N - 1)
    return child


def show(individual):
    print("    " + "".join(chr(65 + i) for i in range(N)))
    for row, col in enumerate(individual, 1):
        print(f"{row:3} " + "." * col + "X" + "." * (N - col - 1))


population = [random_individual() for _ in range(POPULATION_SIZE)]

for iteration in range(MAX_ITERATIONS):
    children = []
    for _ in range(int(POPULATION_SIZE * CROSSOVER_RATE / 2)):
        children += crossover(*random.sample(population, 2))
    for _ in range(int(POPULATION_SIZE * MUTATION_RATE)):
        children.append(mutate(random.choice(population)))

    # selekcja: sortujemy po bledzie i zostawiamy najlepszych
    population = sorted(population + children, key=fitness)[:POPULATION_SIZE]

    if fitness(population[0]) == 0:
        break

best = population[0]
print(f"N = {N}, iteracje: {iteration + 1}, blad: {fitness(best)}")
print("Rozwiazanie:", ", ".join(map(str, best)))
show(best)
