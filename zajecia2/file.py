import json

with open("database.json", encoding="utf-8") as f:
    model = json.load(f)

answers = {}  # odpowiedzi

for key, question in model.items():  # klucz, pytanie
    if key.startswith("Q"):
        print(question["text"])
        for i, ans in enumerate(question["answers"], 1):  # odp
            print(f"  {i}. {ans}")
        while True:
            choice = input("Wybierz numer: ").strip()  # wybor
            if choice.isdigit() and 1 <= int(choice) <= len(question["answers"]):
                answers[key] = question["answers"][int(choice) - 1]
                break
            print("Nieprawidłowy wybór, spróbuj ponownie.")  # Invalid choice, try again
        print()

matching = 0  # pasujace
for rule in model.get("rules", []):  # regula
    if all(answers.get(q) == value for q, value in rule["if"].items()):  # wartosc
        matching += 1
        print("Diagnoza:", rule["then"]["diagnosis"])
        print("Akcja:", rule["then"]["action"])
        print()

if matching == 0:
    print("Brak rozwiązania skontaktuj się z agentem.")  # brak rozwiazania