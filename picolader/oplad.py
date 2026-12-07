"""Her gemmer vi en masse konversioner fra vores målte inputs til de tal, vi er intereserret i."""

# imports
from machine import ADC, PWM, Pin, I2C
from utime import ticks_diff, ticks_ms, sleep
import ssd1306 #importer display driver

# global variables/indstillinger
U16_MAX = 65535 # dette tal skal bruges en del til konvertering fra readout til målinger

LOG_FILE = "temperature.csv"
INTERVAL_SECONDS = 0.1

BAT_I_ADC = ADC(26)
BAT_V_ADC = ADC(27)
TEMP_ADC = ADC(28)

OPLADER_PWM = PWM(10, freq=100, duty_u16=0) # en 100Hz PWM som starter med nul output.
MAX_OPLADE_DUTY_CYCLE =  1.05/1.63*U16_MAX #batteriet må max lade med 1.05A, men laderen kan levere op til 1.63A*duty_cycle. Tallet 65535 er max i u16. 

DELTA_TEMP_ALPHA = 0.1 #vi laver et løbende estimat på temperatur-forskellen.
delta_temp = 0 #starter med en forskel på nul

TEMP_LIST = []

#grænser for opladning af batteriet
MIN_V_BAT = 0.2 # hvis vi måler en spænding laver end dette, antager vi at der ikke er batterier i.
MAX_C_TEMP = 50 # hvis vi måler mere end 50 grader, så stopper vi opladningen.
MAX_DELTA_TEMP = 1 #hvis vi måler en højere temperaturændring end 1 C i minuttet, så stopper vi opladningen


# Displayet skal også kobles til.
i2c = I2C(0, scl=Pin(5), sda=Pin(4))
print(i2c.scan())

# vi er interesserede i I_bat, V_pat, C_temp, og delta_temp

def get_readouts(temp_adc = TEMP_ADC, bat_i_adc = BAT_I_ADC, bat_v_adc = BAT_V_ADC)-> tuple:
    """En funktion der aflæser de målinger vi er interesseret i, fra Picoen.

    Args:
        temp_adc:  (ADC class), svarende til Temp output. Default TEMP_ADC.
        bat_i_adc: (ADC class), svarende til Ibat output.  Default BAT_I_ADC.
        bat_v_adc: (ADC class), svarende til Vbat output. Default BAT_V_ADC.

    Returns:
        (C_temp, I_bat, V_pat)
    """
    # 1. vi måler temperaturen:
    Temperature_Vout = TEMP_ADC.read_u16()*3.3 / U16_MAX # konverter u16 output fra 0 til 65535 til volt mellem 0 og 3.3V
    C_temp = (Temperature_Vout-0.291)/0.032 #konverter fra volt til celsius
    # 2. strøm på batteriet
    Current_Vout = BAT_I_ADC.read_u16() * 3.3 / U16_MAX
    I_bat = (Current_Vout/4.3)/0.47
    # 3. spænding på batteriet
    Battery_Vout = (BAT_V_ADC.read_u16()*3.3/U16_MAX) #konverter u16 til volt.
    V_bat = Battery_Vout/(1800/4700) # spænding over batteriet 
    return C_temp, I_bat, V_bat

def measure_d_temp(temp_list = TEMP_LIST):
    """Tager et gennemsnit af målinger på temperatur, og måler derefter forskellen.
    Args:
        temp_list: list(), liste af temperatur målinger
    Returns:
        delta_temp: float(), estimat af temperatur forskel i grader/min
    """
    N = len(temp_list) #antal målinger
    first_half_temp = sum(temp_list[0:(N//2)])/(N//2)
    second_half_temp = sum(temp_list[(N//2):])/(N//2)
    print(first_half_temp,second_half_temp)
    delta_temp = second_half_temp - first_half_temp #dette mål er i grader per N/2 * INTERVAL_SECONDS sekunder
    delta_temp = INTERVAL_SECONDS/(N/2)*60*delta_temp #vi konverterer til grader / minut.
    return delta_temp

# Vi starter en data_logger (løbende)
with open(LOG_FILE, "a") as log:
    if log.tell() == 0:
        log.write("time_s, C_temp, d_temp, V_bat, I_bat, \n")

    start_ms = ticks_ms()
    print("Logging to", LOG_FILE)
    print("Press Ctrl+C to stop.")

    try:
        while True:
            elapsed_s = ticks_diff(ticks_ms(), start_ms) / 1000
            C_temp, I_bat, V_bat = get_readouts() 
            TEMP_LIST.append(C_temp)   
            if len(TEMP_LIST)<100:
                delta_temp = 0 #vi måler intet indtil vi har nok datapunkter
            else:
                delta_temp = measure_d_temp(TEMP_LIST)
            # nu skal vi faktisk bruge målingerne til at styre batteriopladningen
            if V_bat > MIN_V_BAT and C_temp<MAX_C_TEMP and delta_temp<1: # først checke at der sidder batterier i
                OPLADER_PWM.duty_u16(int(0.9*MAX_OPLADE_DUTY_CYCLE))
            else:
                OPLADER_PWM.duty_u16(0) #STOP OPLADNING
            line = "{:.1f},{:.3f},{:.3f},{:.3f},{:.3f}\n".format(elapsed_s, C_temp, delta_temp, V_bat, I_bat)
            log.write(line)
            log.flush()
            print(line, end="")
            
            sleep(INTERVAL_SECONDS)
    except KeyboardInterrupt:
        OPLADER_PWM.duty_u16(0) #stop opladning
        print("Logging stopped.")
    except Exception as e:
        OPLADER_PWM.duty_u16(0) #stop opladning
        print(e)

# vi vil også gerne have en event_logger () [nice to have, maybe need to have]
# 

#
