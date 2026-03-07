
import serial
from collections import deque
import matplotlib.animation as animation
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider,Button,Cursor
import time

# 1. Port série
port = serial.Serial('COM3', 115200, timeout=0.01)
print("Communication etablie...")


MAX_POINTS = 150
MIN_WAITING = 3000
Y_MIN = -100
Y_MAX = 4600
X_STEP = MAX_POINTS//10
Y_STEP = 470
y = deque([0]*MAX_POINTS, maxlen=MAX_POINTS)
x = list(range(MAX_POINTS))
Ts = 5

fig, ax = plt.subplots(figsize=(10, 5))
plt.subplots_adjust(bottom=0.2,top=0.9)
curve, = ax.plot(x, y, lw=1, color='green')
ax.set_xlabel('Time(ms)')

legend = ax.text(0.20, 0.98, '', transform=ax.transAxes,
    fontsize=12, color='black',
    verticalalignment='top',
    bbox=dict(facecolor='white', alpha=0.9, edgecolor='green'),
    animated=True)

coordonnes = ax.annotate("", xy=(0,0), xytext=(10,10),
                    textcoords="offset points",
                    bbox=dict(boxstyle="round", fc="w", alpha=0.8),
                    arrowprops=dict(arrowstyle="->"))
coordonnes.set_visible(False)

slider_axe = plt.axes([0.25, 0.05, 0.45, 0.04], facecolor='lightgray') #[gauche, bas, largeur, hauteur]
btn_axe = plt.axes([0.8, 0.05, 0.1, 0.07])

Ts_slider = Slider(
    ax=slider_axe,
    label='Taux de raffraîchissement (ms) ',
    valmin=1,
    valmax=50,
    valinit=Ts,
    valstep=1
)
Ts_slider.label.set_fontsize(10)
curs = Cursor(ax, useblit=True, color='red', linewidth=1)
Pause_btn = Button(ax=btn_axe,
    label="Pause",
    color='blue',
    hovercolor='yellow')
Pause_btn.label.set_fontsize(12)
Pause_btn.label.set_color('green')
is_paused = False
def play_pause(event):
    global is_paused
    if is_paused:
        signal.resume()
        Pause_btn.label.set_text('Pause')
        Pause_btn.label.set_color('red')
        is_paused = not is_paused
    else:
        signal.pause()
        Pause_btn.label.set_text('Play')
        Pause_btn.label.set_color('green')
        is_paused = not is_paused
Pause_btn.on_clicked(play_pause)

def update_Ts(val):
    global Ts
    Ts = float(val)
    signal.event_source.interval = float(val)
    if val < 10:
        Ts_slider.label.set_color('red')
    else:
        Ts_slider.label.set_color('black')

def on_move(event):
    if event.inaxes == ax:
        xdata = int(event.xdata)
        ydata = int(event.ydata)
        coordonnes.xy = (xdata, ydata)
        coordonnes.set_text(f"({xdata}, {ydata})")
        coordonnes.set_visible(True)
    else:
        coordonnes.set_visible(False)
    fig.canvas.draw_idle()
fig.canvas.mpl_connect('motion_notify_event', on_move)

def map(input_val, in_max, in_min, out_max, out_min):
    return (((input_val - in_min) * (out_max - out_min)) // (in_max - in_min)) + out_min

def init():
    global Ts
    ax.set_ylim(Y_MIN, Y_MAX)
    ax.set_xlim(0, MAX_POINTS)
    ax.set_title("RP2040-zero - Aqcuisition de signal en Temps Réel")
    ax.set_xticks(range(0, MAX_POINTS, X_STEP))
    ax.set_yticks(range(Y_MIN, Y_MAX, Y_STEP))
    ax.grid(True, linestyle=':', alpha=0.5)
    legend.set_text('')
    return curve, legend

Ts_slider.on_changed(update_Ts)

rise_time = 0
ready_to_measure = True
in_rising_phase = False
ti = 0
tf = 0

def plotting(frame):
    global Ts, rise_time, in_rising_phase, ready_to_measure,ti, tf
    while port.in_waiting > 0:
        try:
            line = port.readline().decode('utf-8', errors='ignore').strip()
            if not line: continue
            if line == "Done":
                port.close(); plt.close(fig); return
            value = int(line)
            pot = map(value, 0, 65535, 0, 4095)
            y.append(pot)

            v_max = 4095
            low = 0.022 * v_max
            high = 0.995 * v_max

            if pot < low:
                ready_to_measure = True
                in_rising_phase = False

            elif pot >= low and ready_to_measure and not in_rising_phase:
                ti = time.time()
                in_rising_phase = True
                ready_to_measure = False

            elif pot >= high and in_rising_phase:
                tf = time.time()
                rise_time = (tf - ti)*1000
                in_rising_phase = False
        except Exception as e:
            print(f"Erreur : {e}")
            continue

    curve.set_ydata(y)
    legend.set_text(f"y = {y[-1]} | Max = {max(y)} | Ts = {1}ms | Temps de montée = {rise_time:.1f}ms")
    return curve, legend, coordonnes

signal = animation.FuncAnimation(fig, plotting, init_func=init, interval=Ts, blit=True, cache_frame_data=False)

try:
    # plt.tight_layout()
    plt.show()
finally:
    port.close()
    print("Port ferme.")
