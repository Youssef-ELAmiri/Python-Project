from machine import Pin, UART, ADC
import machine
import time
# import sys,select

analog_in = ADC(Pin(36))
analog_in.atten(ADC.ATTN_11DB)
analog_in.width(ADC.WIDTH_12BIT)

# analog_in2 = ADC(Pin(35))
# analog_in2.atten(ADC.ATTN_11DB)
# analog_in2.width(ADC.WIDTH_12BIT)

stop = Pin(32, Pin.IN, Pin.PULL_DOWN)
# port = UART(1, baudrate=115200, tx=17, rx=16)

Ts = 10
# poll = select.poll()
# poll.register(sys.stdin, select.POLLIN)

print("ESP32_READY")
#print("ESP32 frequency : ",machine.freq())
machine.freq(240000000)
#print("ESP32 frequency : ",machine.freq())
#print("Data written : \n")
#time.sleep(3)

#t1 = time.ticks_us()
#t2 = time.ticks_us()
# elapsed_time = 0

while (stop.value() != 1):
    pot = analog_in.read()
    # Ts_pot = analog_in2.read()
    # if Ts_pot >= 0 and Ts_pot <= 4095 :
    #     Ts = int(((Ts_pot*100000)/4095) + 10)
    # else:
    #     Ts = Ts//2
    #t2 = time.ticks_us()
    #elapsed_time = time.ticks_diff(t2, t1) - elapsed_time
    #print(f"{elapsed_time},{pot}\n")
    # print(f"pot:{pot}\n")
    #print(f"{pot}\n")
    print(pot)
    time.sleep_us(1)
    # print(Ts)
    # if (stop.value() == 1):
    #     print("Done\n")
