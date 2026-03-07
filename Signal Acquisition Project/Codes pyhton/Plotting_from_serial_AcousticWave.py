import serial
from collections import deque
import matplotlib.animation as animation
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button, Cursor
import numpy as np

try:
    port = serial.Serial('COM3', 115200, timeout=0.01)
    print("Communication établie...")
except Exception as e:
    print(f"Erreur de port: {e}")
    exit()

FS = 12500
MAX_POINTS = 300
MAX_FREQ = 5000
MIN_WAITING = 50000
Y_MIN, Y_MAX = -4200, 5000
X_STEP, Y_STEP = 25, 919
offset = 860
Ts = 10

x = list(range(MAX_POINTS))
y = deque([0]*MAX_POINTS, maxlen=MAX_POINTS)

# CORRECTION 1 : L'axe X du spectre DOIT être calculé sur MAX_POINTS
spectre_x = np.fft.rfftfreq(MAX_POINTS, 1/FS)
spectre_y = np.zeros(len(spectre_x))
freq = deque([0]*100, maxlen=100)

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 6))
plt.subplots_adjust(bottom=0.2, top=0.95, left=0.15, right=0.9, hspace=0.4)

curve, = ax1.plot(x, y, lw=1, color='green')
spectre, = ax2.plot(spectre_x, spectre_y, lw=1, color='blue')

ax1.set_xlabel('Temps')
ax1.set_ylabel('Amplitude (3.3V/4095)')
ax2.set_xlabel('Fréquence (Hz)')
ax2.set_ylabel('Amplitude (mdB)')

legend1 = ax1.text(0.4, 0.96, '', transform=ax1.transAxes,
    fontsize=8, color='black', verticalalignment='top',
    bbox=dict(facecolor='white', alpha=0.9, edgecolor='green'),
    animated=True)
legend2 = ax2.text(0.3, 0.96, '', transform=ax2.transAxes,
    fontsize=8, color='black', verticalalignment='top',
    bbox=dict(facecolor='white', alpha=0.9, edgecolor='green'),
    animated=True)

slider_axe = plt.axes([0.25, 0.04, 0.45, 0.03], facecolor='lightgray')
btn_axe = plt.axes([0.8, 0.03, 0.08, 0.06])

Ts_slider = Slider(ax=slider_axe, label='Rafraîchissement (ms) ', valmin=1, valmax=100, valinit=Ts, valstep=1)
Pause_btn = Button(ax=btn_axe, label="Pause", color='lightblue', hovercolor='yellow')
# curs = Cursor(ax1, useblit=True, color='red', linewidth=1)

is_paused = False

def play_pause(event):
    global is_paused
    if is_paused:
        sig.resume()  # CORRECTION 4 : On utilise 'ani' et pas 'signal'
        Pause_btn.label.set_text('Pause')
        Pause_btn.label.set_color('black')
    else:
        sig.pause()
        Pause_btn.label.set_text('Play')
        Pause_btn.label.set_color('green')
    is_paused = not is_paused

Pause_btn.on_clicked(play_pause)

def update_Ts(val):
    global Ts
    Ts = float(val)
    sig.event_source.interval = Ts

Ts_slider.on_changed(update_Ts)

# def on_move(event):
#     if event.inaxes == ax1:
#         coordonnes.xy = (int(event.xdata), int(event.ydata))
#         coordonnes.set_text(f"({int(event.xdata)}, {int(event.ydata)})")
#         coordonnes.set_visible(True)
#     else:
#         coordonnes.set_visible(False)
#     fig.canvas.draw_idle()
# fig.canvas.mpl_connect('motion_notify_event', on_move)

def map(input_val, in_MAX, in_min, out_MAX, out_min):
    return (((input_val - in_min) * (out_MAX - out_min)) // (in_MAX - in_min)) + out_min

def init():
    ax1.set_ylim(Y_MIN, Y_MAX)
    ax1.set_xlim(0, MAX_POINTS)
    ax1.set_title("RP2040 Zero - Acquisition Temps Réel")
    ax1.grid(True, linestyle=':', alpha=0.5)
    
    # CORRECTION 2 : On adapte l'échelle Y du spectre (jusqu'à 4096 environ)
    # L'axe X va jusqu'à FS/2 (soit 500 Hz si FS=1000)
    ax2.set_ylim(0, 5)
    ax2.set_xlim(0, MAX_FREQ)
    ax2.set_title("Spectre Signal")
    # ax2.set_xticks(range(0, MAX_FREQ, MAX_FREQ//20))
    ax2.set_yticks(np.linspace(0,500,10))
    ax2.grid(True, linestyle=':', alpha=0.5)
    
    legend1.set_text('')
    legend2.set_text('')
    return curve, spectre, legend1, legend2
frequency = 0
def plotting(frame):
    global frequency,i
    k = 0
    while port.in_waiting > 0 and k < MAX_POINTS:
        try:
            if port.in_waiting > MIN_WAITING:
                port.reset_input_buffer()
                print("Buffer vidé (surcharge)")
            line = port.readline().decode('utf-8', errors='ignore').strip()
            if line == "Done":
                port.close()
                plt.close(fig)
                return curve, spectre, legend1
            elif line:
                value = int(line)
                pot = map(value, 0, 65535, -4095+offset, 4095+offset)
                y.append(pot)
                k += 1
        except Exception:
            pass

    curve.set_ydata(y)
    y_vals = np.array(y)
    y_vals_centered = y_vals - np.mean(y_vals)

    fft = np.fft.rfft(y_vals_centered)
    ampli = (1.5 / (MAX_POINTS)) * np.abs(fft)

    spectre.set_ydata(ampli)
    # ax2.set_ylim(0, max(ampli) + 50)
    frequency_index = np.argmax(ampli)
    frequency = spectre_x[frequency_index]
    freq.append(frequency)
    freq_max = int(max(freq))
    legend1.set_text(f"y = {y[-1]} | Max = {max(y)} | Min {min(y)}")
    legend2.set_text(f"Max amplitude = {np.max(ampli):.2f} | Frequency = {frequency:.2f} | Max Freq = {freq_max} ")

    if freq_max > 0:
        limite_freq_max = freq_max * 2
        if ax2.get_xlim()[1] < limite_freq_max:
            ax2.set_xlim(0, limite_freq_max)
            ax2.set_xticks(range(0, limite_freq_max, limite_freq_max // 15))
            fig.canvas.draw_idle()
        elif ax2.get_xlim()[1] > limite_freq_max*3:
            ax2.set_xlim(0, limite_freq_max)
            ax2.set_xticks(range(0, limite_freq_max, limite_freq_max // 15))
            fig.canvas.draw_idle()

    return curve, spectre, legend1, legend2

sig = animation.FuncAnimation(fig, plotting, init_func=init, interval=Ts, blit=True, cache_frame_data=False)

try:
    plt.show()
finally:
    if port.is_open:
        port.close()
    print("Port fermé.")