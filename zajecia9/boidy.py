import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.patches import Circle, Wedge
from matplotlib.widgets import Button, RadioButtons, Slider

WIDTH, HEIGHT = 100, 70          # swiat zawija sie na krawedziach (torus)
N = 150
MAX_SPEED = 0.8
MIN_SPEED = 0.3
MAX_ACC = 0.05                   # maksymalne przyspieszenie na klatke
MAX_TURN = np.radians(8)         # maksymalna zmiana kierunku na klatke (flicker-free)
SEP_DIST = 2.5                   # ponizej tej odleglosci boidy sie odpychaja
OBSTACLE_MARGIN = 4              # od tej odleglosci od brzegu przeszkody boid zaczyna skrecac

rng = np.random.default_rng()
pos = rng.uniform((0, 0), (WIDTH, HEIGHT), (N, 2))
angles = rng.uniform(0, 2 * np.pi, N)
vel = np.column_stack([np.cos(angles), np.sin(angles)]) * MAX_SPEED
obstacles = [(30, 35, 6), (70, 20, 5), (75, 52, 4)]      # (x, y, promien)


def limit(v, max_len):
    length = np.linalg.norm(v, axis=1, keepdims=True)
    return np.where(length > max_len, v / np.maximum(length, 1e-9) * max_len, v)


def offsets():
    # diff[i, j] = wektor od boida i do boida j (najkrotszy, z zawijaniem swiata)
    diff = pos[None, :, :] - pos[:, None, :]
    diff[..., 0] -= WIDTH * np.round(diff[..., 0] / WIDTH)
    diff[..., 1] -= HEIGHT * np.round(diff[..., 1] / HEIGHT)
    return diff, np.linalg.norm(diff, axis=2)


# Wyznaczanie sasiadow: tylko boidy w kacie widzenia, potem wybrana metryka
def neighbours(diff, dist, metric, radius, k, fov):
    heading = vel / np.linalg.norm(vel, axis=1, keepdims=True)
    cos = (diff * heading[:, None, :]).sum(axis=2) / np.maximum(dist, 1e-9)
    visible = cos >= np.cos(np.radians(fov) / 2)
    np.fill_diagonal(visible, False)

    in_radius = visible & (dist < radius)
    if metric == "odleglosc":
        return in_radius

    d = np.where(visible, dist, np.inf)
    nearest = np.argpartition(d, k, axis=1)[:, :k]          # k najblizszych widocznych
    knn = np.zeros_like(visible)
    np.put_along_axis(knn, nearest, True, axis=1)
    knn &= visible                                          # gdy widocznych jest mniej niz k
    if metric == "kNN":
        return knn
    return knn & in_radius                                  # mieszana


def step():
    global pos, vel
    diff, dist = offsets()
    mask = neighbours(diff, dist, metric_radio.value_selected, radius_slider.val,
                      int(k_slider.val), fov_slider.val)
    count = mask.sum(axis=1, keepdims=True)
    has = count[:, 0] > 0
    safe = np.maximum(count, 1)

    # cohesion - w strone srodka masy sasiadow
    cohesion = (diff * mask[..., None]).sum(axis=1) / safe
    # alignment - do sredniej predkosci sasiadow
    alignment = (vel[None, :, :] * mask[..., None]).sum(axis=1) / safe - vel
    # separation - odpychanie od zbyt bliskich (im blizej, tym mocniej)
    close = mask & (dist < SEP_DIST)
    separation = -(diff * (close / np.maximum(dist, 1e-9) ** 2)[..., None]).sum(axis=1)

    cohesion[~has] = 0
    alignment[~has] = 0
    acc = (cohesion_slider.val * 0.01 * cohesion
           + alignment_slider.val * 0.05 * alignment
           + separation_slider.val * 0.5 * separation)

    # separation od przeszkod
    for ox, oy, r in obstacles:
        away = pos - (ox, oy)
        d = np.linalg.norm(away, axis=1, keepdims=True)
        gap = np.maximum(d - r, 0.1)
        near = gap < OBSTACLE_MARGIN
        acc += np.where(near, away / d * (OBSTACLE_MARGIN / gap) * 0.1, 0)

    acc = limit(acc, MAX_ACC)
    new_vel = vel + acc

    # ograniczenie skretu - obracamy stara predkosc maksymalnie o MAX_TURN
    old_angle = np.arctan2(vel[:, 1], vel[:, 0])
    turn = np.arctan2(new_vel[:, 1], new_vel[:, 0]) - old_angle
    turn = (turn + np.pi) % (2 * np.pi) - np.pi
    angle = old_angle + np.clip(turn, -MAX_TURN, MAX_TURN)
    speed = np.clip(np.linalg.norm(new_vel, axis=1), MIN_SPEED, MAX_SPEED)
    vel = np.column_stack([np.cos(angle), np.sin(angle)]) * speed[:, None]

    pos = (pos + vel) % (WIDTH, HEIGHT)
    return mask


def update(frame):
    mask = step()
    arrows.set_offsets(pos)
    arrows.set_UVC(vel[:, 0], vel[:, 1])
    colors = np.full(N, "tab:blue", dtype=object)
    colors[mask[0]] = "tab:orange"                    # sasiedzi wyroznionego boida
    colors[0] = "tab:red"
    arrows.set_color(colors)

    # stozek widzenia wyroznionego boida
    heading = np.degrees(np.arctan2(vel[0, 1], vel[0, 0]))
    view.set_center(pos[0])
    view.set_radius(radius_slider.val)
    view.set_theta1(heading - fov_slider.val / 2)
    view.set_theta2(heading + fov_slider.val / 2)
    ax.set_title(f"Boidy: {N}, sasiedzi czerwonego: {mask[0].sum()}")
    return arrows, view


def add_obstacle(event):
    if event.inaxes is ax and event.button == 1:
        obstacles.append((event.xdata, event.ydata, 3))
        ax.add_patch(Circle((event.xdata, event.ydata), 3, color="gray"))


def clear_obstacles(event):
    obstacles.clear()
    for patch in [p for p in ax.patches if isinstance(p, Circle)]:
        patch.remove()


# interfejs: swiat u gory, kontrolki na dole
fig = plt.figure(figsize=(11, 9))
ax = fig.add_axes([0.05, 0.33, 0.9, 0.62])
ax.set_xlim(0, WIDTH)
ax.set_ylim(0, HEIGHT)
ax.set_aspect("equal")
ax.set_xticks([])
ax.set_yticks([])
for ox, oy, r in obstacles:
    ax.add_patch(Circle((ox, oy), r, color="gray"))
view = Wedge(pos[0], 10, 0, 120, color="tab:red", alpha=0.12)
ax.add_patch(view)
arrows = ax.quiver(pos[:, 0], pos[:, 1], vel[:, 0], vel[:, 1], color="tab:blue",
                   angles="xy", scale_units="xy", scale=0.45, width=0.004, headwidth=4)

fig.text(0.05, 0.27, "Metryka sasiadow")
metric_radio = RadioButtons(fig.add_axes([0.05, 0.12, 0.17, 0.14]), ["odleglosc", "kNN", "mieszana"])
cohesion_slider = Slider(fig.add_axes([0.35, 0.26, 0.35, 0.025]), "cohesion", 0, 3, valinit=1)
alignment_slider = Slider(fig.add_axes([0.35, 0.22, 0.35, 0.025]), "alignment", 0, 3, valinit=1)
separation_slider = Slider(fig.add_axes([0.35, 0.18, 0.35, 0.025]), "separation", 0, 3, valinit=1)
radius_slider = Slider(fig.add_axes([0.35, 0.14, 0.35, 0.025]), "promien", 2, 30, valinit=10)
k_slider = Slider(fig.add_axes([0.35, 0.10, 0.35, 0.025]), "k", 1, 20, valinit=7, valstep=1)
fov_slider = Slider(fig.add_axes([0.35, 0.06, 0.35, 0.025]), "kat widzenia", 30, 360, valinit=120)
clear_button = Button(fig.add_axes([0.8, 0.14, 0.15, 0.06]), "Usun przeszkody")
clear_button.on_clicked(clear_obstacles)
fig.text(0.78, 0.08, "LPM na planszy - dodaj przeszkode", fontsize=8)
fig.canvas.mpl_connect("button_press_event", add_obstacle)

animation = FuncAnimation(fig, update, interval=30, blit=False, cache_frame_data=False)

if __name__ == "__main__":
    plt.show()
