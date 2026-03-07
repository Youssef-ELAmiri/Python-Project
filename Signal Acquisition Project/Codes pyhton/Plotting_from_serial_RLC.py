
import serial
from collections import deque
import matplotlib.animation as animation
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider,Button,Cursor
import numpy as np

port = serial.Serial('COM3', 115200, timeout=0.01)
print("Communication établie...")

MAX_POINTS = 500
MIN_WAITING = 3000
Y_MIN = -3.4
Y_MAX = 3.4
X_STEP = 25
Y_STEP = 0.58
offset = 0
y0 = deque([0]*MAX_POINTS, maxlen=MAX_POINTS)
y1 = deque([0]*MAX_POINTS, maxlen=MAX_POINTS)
y2 = deque([0]*MAX_POINTS, maxlen=MAX_POINTS)
x = list(range(MAX_POINTS))

Ts = 10

fig, ax = plt.subplots(figsize=(10, 5))
plt.subplots_adjust(bottom=0.2,top=0.9)
curve0, = ax.plot(x, y0, lw=1, color='green')
curve1, = ax.plot(x, y1, lw=1, color='red')
curve2, = ax.plot(x, y2, lw=1, color='blue')
ax.set_xlabel('Time(ms)')
ax.set_ylabel('Amplitude')

legend = ax.text(0.2, 0.98, '', transform=ax.transAxes,
    fontsize=9, color='black',
    verticalalignment='top',
    bbox=dict(facecolor='white', alpha=0.9, edgecolor='green'),
    animated=True)

slider_axe = plt.axes([0.25, 0.05, 0.45, 0.04], facecolor='lightgray') #[gauche, bas, largeur, hauteur]
btn_axe = plt.axes([0.8, 0.05, 0.1, 0.07])

Ts_slider = Slider(
    ax=slider_axe,
    label='Taux de raffraîchissement (ms) ',
    valmin=1,
    valmax=100,
    valinit=Ts,
    valstep=1
)
Ts_slider.label.set_fontsize(10)
# curs = Cursor(ax, useblit=True, color='red', linewidth=1)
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


# def on_move(event):
#     if event.inaxes == ax:
#         xdata = int(event.xdata)
#         ydata = int(event.ydata)
#         coordonnes.xy = (xdata, ydata)
#         coordonnes.set_text(f"({xdata}, {ydata})")
#         coordonnes.set_visible(True)
#     else:
#         coordonnes.set_visible(False)
#     fig.canvas.draw_idle()
# fig.canvas.mpl_connect('motion_notify_event', on_move)

def map(input_val, in_max, in_min, out_max, out_min):
    return (((input_val - in_min) * (out_max - out_min)) / (in_max - in_min)) + out_min
# def to_volt(input_val, in_max, in_min, out_max, out_min):
#     return (((input_val - in_min) * (out_max - out_min)) // (in_max - in_min)) + out_min

def init():
    global Ts
    ax.set_ylim(Y_MIN, Y_MAX)
    ax.set_xlim(0, MAX_POINTS)
    ax.set_title("RP2040 Zero - Aqcuisition de signal circuit RLC en Temps Réel")
    ax.set_xticks(range(0, MAX_POINTS, X_STEP))
    ax.set_yticks(np.linspace(Y_MIN,Y_MAX,10))
    ax.grid(True, linestyle=':', alpha=0.5)
    legend.set_text('')
    return curve0, curve1, curve2, legend

Ts_slider.on_changed(update_Ts)

def plotting(frame):
    global Ts
    while port.in_waiting > 0:
        try:
            if port.in_waiting > MIN_WAITING:
                port.reset_input_buffer()
                print("le port est vidé à cause d'une surcharge de données")
            line = port.readline().decode('utf-8', errors='ignore').strip()
            if line == "Done":
                try:
                    # print("Done")
                    port.close()
                    plt.close(fig)
                    exit()

                except:
                    continue
            if ',' in line:
                values = line.split(',')
                if len(values) == 3:
                    try:
                        signal_1 = map(int(values[0]), 0, 255, -4095+offset, 4095+offset)
                        signal_2 = map(int(values[1]), 0, 255, -4095+offset, 4095+offset)
                        signal_3 = map(int(values[2]), 0, 255, -4095+offset, 4095+offset)
                        Ue = signal_1
                        Uc = signal_2 - signal_3
                        Ul = signal_1 - signal_2
                        y0.append(map(Ue,-4095+offset, 4095+offset,-3.3,3.3))
                        y1.append(map(Uc,-4095+offset, 4095+offset,-3.3,3.3))
                        y2.append(map(Ul,-4095+offset, 4095+offset,-3.3,3.3))
                    except ValueError:
                        continue
        except:
            continue
    curve0.set_ydata(y0)
    curve1.set_ydata(y1)
    curve2.set_ydata(y2)

    legend.set_text(f"Max_Ue = {max(y0):.2f} | Max_Uc = {max(y1):.2f} | Max_Ul = {max(y2):.2f} | Min_Ue {min(y0):.2f} | Ts = {Ts}ms \n                          Green : Ue | Red : Uc | Blue : Ul")
    return curve0, curve1, curve2, legend

signal = animation.FuncAnimation(fig, plotting, init_func=init, interval=Ts, blit=True, cache_frame_data=False)

try:
    # plt.tight_layout()
    plt.show()
finally:
    port.close()
    print("Port fermé.")
