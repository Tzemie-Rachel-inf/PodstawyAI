import heapq, math, tkinter as tk
from tkinter import filedialog

BG, GRID, EDGE, TEXT = "#1e1e2e", "#313244", "#585b70", "#cdd6f4"
COLORS = {"path": "#a6e3a1", "current": "#f38ba8", "closed": "#6c7086", "open": "#f9e2af", "idle": "#45475a"}


def load_graph(path):
    lines = [line.split() for line in open(path) if line.strip()]
    n = int(lines[0][0])
    pos = {i: (int(x), int(y)) for i, (x, y, *_) in enumerate(lines[1:n + 1], 1)}
    edges = {i: set() for i in pos}
    for i, line in enumerate(lines[n + 1:2 * n + 1], 1):
        for j in map(int, line[1:]):
            edges[i].add(j)
            edges[j].add(i)
    return pos, edges


def search(pos, edges, start, goal, mode):
    dist = lambda a, b: math.dist(pos[a], pos[b])
    cost, prev, closed, queue = {start: 0}, {start: None}, set(), [(0, start)]
    while queue:
        node = heapq.heappop(queue)[1]
        if node in closed:
            continue
        closed.add(node)
        if node == goal:
            path = [goal]
            while prev[path[-1]] is not None:
                path.append(prev[path[-1]])
            yield node, closed, cost, path[::-1]
            return
        for nb in edges[node] - closed:
            g = cost[node] + dist(node, nb)
            if g < cost.get(nb, math.inf):
                cost[nb], prev[nb], h = g, node, dist(nb, goal)
                heapq.heappush(queue, ({"Best First": h, "Dijkstra": g, "A*": g + h}[mode], nb))
        yield node, closed, cost, None
    yield None, closed, cost, []


class App:
    def __init__(self, root):
        self.pos, self.edges, self.steps, self.state = {}, {}, None, (None, (), {}, [])
        root.configure(bg=BG)
        bar = tk.Frame(root, bg=BG, pady=6)
        bar.pack()
        style = dict(bg=BG, fg=TEXT, activebackground=GRID, activeforeground=TEXT, highlightthickness=0, bd=0)
        self.mode, self.start, self.goal = tk.StringVar(value="A*"), tk.IntVar(value=1), tk.IntVar(value=1)
        tk.Button(bar, text="Load", command=self.load, **style, padx=10).pack(side="left")
        for name in ("Best First", "Dijkstra", "A*"):
            tk.Radiobutton(bar, text=name, variable=self.mode, value=name, command=self.reset, selectcolor=GRID, **style).pack(side="left")
        for label, var in (("Start", self.start), ("Goal", self.goal)):
            tk.Label(bar, text=label, bg=BG, fg=TEXT, padx=4).pack(side="left")
            tk.Entry(bar, textvariable=var, width=4, bg=GRID, fg=TEXT, insertbackground=TEXT, bd=0).pack(side="left")
        for text, command in (("Reset", self.reset), ("Step", self.step), ("Run", self.run)):
            tk.Button(bar, text=text, command=command, **style, padx=10).pack(side="left")
        self.status = tk.Label(root, text="Load a graph file", bg=BG, fg=TEXT, font=("TkDefaultFont", 12, "bold"))
        self.status.pack()
        self.canvas = tk.Canvas(root, bg=BG, width=700, height=700, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Configure>", lambda e: self.draw())

    def load(self):
        if path := filedialog.askopenfilename():
            self.pos, self.edges = load_graph(path)
            self.start.set(1)
            self.goal.set(len(self.pos))
            self.reset()

    def reset(self):
        if self.pos:
            self.steps = search(self.pos, self.edges, self.start.get(), self.goal.get(), self.mode.get())
            self.state = (None, (), {}, [])
            self.status.config(text=self.mode.get())
            self.draw()

    def step(self):
        if not (state := self.steps and next(self.steps, None)):
            return False
        node, closed, cost, path = state
        self.state = (node, closed, cost, path or [])
        if path is not None:
            self.status.config(text=f"{self.mode.get()}: length {cost[path[-1]]:.2f}, visited {len(closed)}" if path else "No path")
            self.steps = None
        self.draw()
        return True

    def run(self):
        if self.step():
            self.canvas.after(150, self.run)

    def draw(self):
        c, (current, closed, cost, path) = self.canvas, self.state
        c.delete("all")
        if not self.pos:
            return
        xs, ys = [p[0] for p in self.pos.values()], [p[1] for p in self.pos.values()]
        scale = min(c.winfo_width() / (max(xs) - min(xs) + 2), c.winfo_height() / (max(ys) - min(ys) + 2))
        ox, oy = (c.winfo_width() - (max(xs) - min(xs)) * scale) / 2, (c.winfo_height() + (max(ys) - min(ys)) * scale) / 2
        gx, gy = lambda x: ox + (x - min(xs)) * scale, lambda y: oy - (y - min(ys)) * scale
        xy = lambda v: (gx(self.pos[v][0]), gy(self.pos[v][1]))
        for i in range(min(xs), max(xs) + 1):
            c.create_line(gx(i), 0, gx(i), c.winfo_height(), fill=GRID)
        for i in range(min(ys), max(ys) + 1):
            c.create_line(0, gy(i), c.winfo_width(), gy(i), fill=GRID)
        for a in self.edges:
            for b in self.edges[a]:
                c.create_line(*xy(a), *xy(b), fill=EDGE, width=2)
        if len(path) > 1:
            c.create_line(*[p for v in path for p in xy(v)], fill=COLORS["path"], width=6, capstyle="round", joinstyle="round")
        r = scale / 4
        for v in self.pos:
            kind = "path" if v in path else "current" if v == current else "closed" if v in closed else "open" if v in cost else "idle"
            (x, y), ring = xy(v), "#89b4fa" if v in (self.start.get(), self.goal.get()) else BG
            c.create_oval(x - r, y - r, x + r, y + r, fill=COLORS[kind], outline=ring, width=3)
            c.create_text(x, y, text=v, fill=BG if kind != "idle" else TEXT, font=("TkDefaultFont", max(7, int(r / 2)), "bold"))
            if v in cost:
                c.create_text(x + r * 0.7, y - r * 0.7, text=f"{cost[v]:.1f}", fill=TEXT, font=("TkDefaultFont", 8), anchor="sw")


root = tk.Tk()
root.title("Best First / Dijkstra / A*")
App(root)
root.mainloop()
