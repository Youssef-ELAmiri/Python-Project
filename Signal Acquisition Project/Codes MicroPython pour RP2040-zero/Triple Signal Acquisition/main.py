#Triple Signal Acquisiton
from machine import Pin, ADC
import machine
import time

machine.freq(250000000)

analog_in_1 = ADC(Pin(27))
analog_in_2 = ADC(Pin(28))
analog_in_3 = ADC(Pin(26))

def map(input_val, in_max, in_min, out_max, out_min):
    return (((input_val - in_min) * (out_max - out_min)) // (in_max - in_min)) + out_min


while True:
    #print("Starting analog acquisition...")
    #t1 = time.ticks_us()
    signal_1 = map(analog_in_1.read_u16(),0,65535,0,255)
    signal_2 = map(analog_in_2.read_u16(),0,65535,0,255)
    signal_3 = map(analog_in_3.read_u16(),0,65535,0,255)
    
    #print("pot : ",end="")
    print(f"{signal_1},{signal_2},{signal_3}")
    #t2 = time.ticks_us()
    #print(f"t = {time.ticks_diff(t2,t1)}")
    #time.sleep_us(100)
