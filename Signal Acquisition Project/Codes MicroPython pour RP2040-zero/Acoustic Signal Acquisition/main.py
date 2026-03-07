#Acoustic Signal Acquisition
from machine import Pin, ADC
import machine
import time

machine.freq(250000000)
analog_in = ADC(Pin(28))

while True:
    #print("Starting analog acquisition...")
    # t1 = time.ticks_us()
    
    signal = analog_in.read_u16()
    
    #print("pot : ",end="")
    print(signal)
    time.sleep_us(10)
    
    # t2 = time.ticks_us()
    # print(f"t = {time.ticks_diff(t2,t1)}")
    # i += 1
