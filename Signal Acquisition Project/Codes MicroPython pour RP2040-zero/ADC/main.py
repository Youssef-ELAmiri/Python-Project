#General Signal Acquisition
from machine import Pin, ADC
import machine
import time

machine.freq(250000000)
analog_in = ADC(Pin(28))
#i = 0

while True:
    #print("Starting analog acquisition...")
    #t1 = time.ticks_ms()
    pot = analog_in.read_u16()
    #print("pot : ",end="")
    print(pot)
    
    time.sleep_ms(5)
    #t2 = time.ticks_ms()
    #print(f"t = {time.ticks_diff(t2,t1)}")
    #i += 1
    #temps d'échantionnage = 5 ms
    #Taux d'échantionnage  = 200 Hz
