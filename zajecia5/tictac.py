import random
import tkinter as tk

USER = "X"
COMPUTER = "O"
EMPTY = ""
WIN_SCORE = 1000000

board = []
buttons = []
lines = []
N = 3
K = 3
MAX_DEPTH = 9
game_over = False


# Wszystkie linie wygrywajace: lista K indeksow pol (poziomo, pionowo, ukosy)
def make_lines():
    result = []
    for r in range(N):
        for c in range(N):
            for dr, dc in [(0, 1), (1, 0), (1, 1), (1, -1)]:
                end_r, end_c = r + dr * (K - 1), c + dc * (K - 1)
                if 0 <= end_r < N and 0 <= end_c < N:
                    result.append([(r + dr * i) * N + c + dc * i for i in range(K)])
    return result


# Zwraca USER, COMPUTER albo None
def winner():
    for line in lines:
        cells = [board[i] for i in line]
        if cells[0] != EMPTY and cells.count(cells[0]) == K:
            return cells[0]
    return None


# Ocena pozycji na limicie glebokosci: im wiecej znakow w "otwartej" linii, tym lepiej
def evaluate():
    score = 0
    for line in lines:
        cells = [board[i] for i in line]
        if USER not in cells:
            score += 10 ** cells.count(COMPUTER)
        if COMPUTER not in cells:
            score -= 10 ** cells.count(USER)
    return score


# Minimax: komputer maksymalizuje, uzytkownik minimalizuje wynik komputera
def minimax(depth, maximizing):
    win = winner()
    if win == COMPUTER:
        return WIN_SCORE + depth      # szybsza wygrana = lepiej
    if win == USER:
        return -WIN_SCORE - depth
    moves = [i for i in range(N * N) if board[i] == EMPTY]
    if not moves:
        return 0                      # remis
    if depth == 0:
        return evaluate()

    scores = []
    for m in moves:
        board[m] = COMPUTER if maximizing else USER
        scores.append(minimax(depth - 1, not maximizing))
        board[m] = EMPTY
    return max(scores) if maximizing else min(scores)


def computer_move():
    moves = [i for i in range(N * N) if board[i] == EMPTY]
    if len(moves) == N * N:
        play(random.choice(moves), COMPUTER)   # pusta plansza - nie liczymy
        return

    best_score = None
    best_moves = []
    for m in moves:
        board[m] = COMPUTER
        score = minimax(MAX_DEPTH - 1, False)
        board[m] = EMPTY
        if best_score is None or score > best_score:
            best_score, best_moves = score, [m]
        elif score == best_score:
            best_moves.append(m)
    play(random.choice(best_moves), COMPUTER)


# Wykonanie ruchu i sprawdzenie konca gry
def play(i, player):
    global game_over
    board[i] = player
    buttons[i].config(text=player)

    win = winner()
    if win:
        status.config(text="Wygrywa " + ("uzytkownik" if win == USER else "komputer"))
        game_over = True
    elif EMPTY not in board:
        status.config(text="Remis")
        game_over = True
    else:
        status.config(text="Twoj ruch" if player == COMPUTER else "Komputer mysli...")


def click(i):
    if game_over or board[i] != EMPTY:
        return
    play(i, USER)
    if not game_over:
        root.after(50, computer_move)     # chwila na odswiezenie okna


def new_game():
    global board, buttons, lines, N, K, MAX_DEPTH, game_over
    N = int(size_box.get())
    MAX_DEPTH = int(depth_box.get())
    K = min(N, 4)                         # 3x3 -> 3 w linii, wieksze -> 4
    lines = make_lines()
    board = [EMPTY] * (N * N)
    game_over = False

    for b in buttons:
        b.destroy()
    buttons = []
    for i in range(N * N):
        b = tk.Button(board_frame, text="", width=3, height=1, font=("Arial", 20),
                      command=lambda i=i: click(i))
        b.grid(row=i // N, column=i % N)
        buttons.append(b)

    if first.get() == "komputer":
        status.config(text="Komputer mysli...")
        root.after(50, computer_move)
    else:
        status.config(text="Twoj ruch")


root = tk.Tk()
root.title("Kolko i krzyzyk - minimax")

# Ustawienia
settings = tk.Frame(root)
settings.pack(padx=10, pady=10)

tk.Label(settings, text="Rozmiar planszy").grid(row=0, column=0, sticky="w")
size_box = tk.Spinbox(settings, from_=3, to=10, width=5)
size_box.delete(0, "end")
size_box.insert(0, "3")
size_box.grid(row=0, column=1)

tk.Label(settings, text="Glebokosc minimaxa").grid(row=1, column=0, sticky="w")
depth_box = tk.Spinbox(settings, from_=1, to=20, width=5)
depth_box.delete(0, "end")
depth_box.insert(0, "9")
depth_box.grid(row=1, column=1)

tk.Label(settings, text="Kto zaczyna").grid(row=2, column=0, sticky="w")
first = tk.StringVar(value="uzytkownik")
tk.OptionMenu(settings, first, "uzytkownik", "komputer").grid(row=2, column=1, sticky="ew")

tk.Button(settings, text="Nowa gra", command=new_game).grid(row=3, column=0, columnspan=2, pady=5)

status = tk.Label(root, text="", font=("Arial", 12))
status.pack()

board_frame = tk.Frame(root)
board_frame.pack(padx=10, pady=10)

new_game()
root.mainloop()