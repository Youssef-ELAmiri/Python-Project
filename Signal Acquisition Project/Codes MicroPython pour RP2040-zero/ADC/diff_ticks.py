from machine import Pin, ADC
import machine
import time

machine.freq(250000000)
analog_in = ADC(Pin(28))
buf = [0]*1000
time_buf = [0]*1000
ellapsed_time = 0
t1 = time.ticks_us()
for i in range(5):
    pot = analog_in.read_u16()
    buf[i] = pot
    t2 = time.ticks_us()
    #ellapsed_time += time.ticks_diff(t2,t1)
    print(f"t = {time.ticks_diff(t2,t1)}")

#print(f"t = {ellapsed_time}")


