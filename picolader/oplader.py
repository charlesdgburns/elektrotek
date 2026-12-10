"""Her gemmer vi en masse konversioner fra vores målte inputs til de tal, vi er intereserret i."""

# imports
from machine import ADC, PWM, Pin, I2C
from utime import ticks_diff, ticks_ms, sleep

# global variables/indstillinger
U16_MAX = 65535 # dette tal skal bruges en del til konvertering fra readout til målinger

INTERVAL_HZ = 1 # 50Hz opdatering af display
TEMP_HISTORY_SIZE = 100

BAT_I_ADC = ADC(26)
BAT_V_ADC = ADC(27)
TEMP_ADC = ADC(28)

OPLADER_PWM = PWM(10, freq=100, duty_u16=0) # en 100Hz PWM som starter med nul output.
MAX_OPLADE_DUTY_CYCLE =  1.05/1.63*U16_MAX #batteriet må max lade med 1.05A, men laderen kan levere op til 1.63A*duty_cycle. Tallet 65535 er max i u16. 

#grænser for opladning af batteriet
EMPTY_V_BAT = 7.0 # hvis vi måler en spænding højere end dette, cirka 8.6V, antager vi at der ikke er batterier i.
MAX_V_BAT = 6.0 # Batterier fuldt opladt
MAX_C_TEMP = 50 # hvis vi måler mere end 50 grader, så stopper vi opladningen.
MAX_DELTA_TEMP = 1 #hvis vi måler en højere temperaturændring end 1 C i minuttet, så stopper vi opladningen

# For at få bedre mål, så foretager vi noget eksponentiel smoothing
MIN_ALPHA = 2/(60*INTERVAL_HZ+1) #smoothing alpha with centre of mass at a 1 minute window
LAST_C_TEMP = None #initialise 
LAST_V_BAT = None  #initialise 
LAST_I_BAT = None  #initialise 

# Når vi måler delta_temp, kan vi justere lidt på visse parametre:
delta_temp = 0 #starter med en forskel på nul
TEMP_LIST = [] #og en tom liste
N_TEMP_MEASURES = 60

# Vi initialisere nogle variabler der bliver justeret i løbet af opladning.
time_s = 0
Wh_bat = 0
status = "Indsaet batteri"
stop_reason = ""


## Funktioner

def get_readouts(temp_adc = TEMP_ADC, bat_i_adc = BAT_I_ADC, bat_v_adc = BAT_V_ADC)-> tuple[float,float,float,float]:
    """En funktion der aflæser de målinger vi er interesseret i, fra Picoen.

    Args:
        temp_adc:  (ADC class), svarende til Temp output. Default TEMP_ADC.
        bat_i_adc: (ADC class), svarende til Ibat output.  Default BAT_I_ADC.
        bat_v_adc: (ADC class), svarende til Vbat output. Default BAT_V_ADC.

    Returns:
        (C_temp, I_bat, V_pat)
    """
    # 1. vi måler temperaturen:
    Temperature_Vout = temp_adc.read_u16()*3.3 / U16_MAX
    C_temp = (Temperature_Vout-0.291)/0.032 #konverter fra volt til celsius
    # 2. strøm på batteriet
    Current_Vout = bat_i_adc.read_u16()* 3.3 / U16_MAX
    I_bat = (Current_Vout/4.3)/0.47
    # 3. spænding på batteriet
    Battery_Vout = bat_v_adc.read_u16()*3.3/U16_MAX
    V_charge = Battery_Vout/(1800/4700) # spænding over batteriet 
    # For at måle hvilespænding vi skal slukke for strøm mens vi måler spænding
    current_charge_state = OPLADER_PWM.duty_u16()
    OPLADER_PWM.duty_u16(0)
    sleep(0.05) # vi skal lige vente på, at signalet når batteriladeren.
    Battery_Vout = bat_v_adc.read_u16()*3.3/U16_MAX
    V_bat = Battery_Vout/(1800/4700) # spænding over batteriet 
    OPLADER_PWM.duty_u16(current_charge_state)
    return C_temp, I_bat, V_bat, V_charge

def smooth_measures(C_temp, I_bat, V_bat, V_charge):
    global LAST_C_TEMP, LAST_I_BAT, LAST_V_BAT, LAST_V_CHARGE
    if LAST_C_TEMP == None or LAST_I_BAT == None or LAST_V_BAT == None:
        LAST_C_TEMP, LAST_I_BAT, LAST_V_BAT, LAST_V_CHARGE = get_readouts()
    C_temp = LAST_C_TEMP*MIN_ALPHA + C_temp*(1-MIN_ALPHA)
    I_bat = LAST_I_BAT*MIN_ALPHA + I_bat*(1-MIN_ALPHA)
    V_bat = LAST_V_BAT*MIN_ALPHA + V_bat*(1-MIN_ALPHA)
    V_charge = LAST_V_CHARGE*MIN_ALPHA + V_charge*(1-MIN_ALPHA)
    #og så opdaterer vi de globale variabler
    LAST_C_TEMP = C_temp
    LAST_I_BAT = I_bat
    LAST_V_BAT = V_bat
    return C_temp, I_bat, V_bat, V_charge

def measure_d_temp(last_C_temp:float, temp_list:list = TEMP_LIST)->float:
    """Tager et gennemsnit af målinger på temperatur, og måler derefter forskellen.
    Args:
        last_C_temp: float(), seneste måling af temperatur
        temp_list: list(), liste af temperatur målinger
    Returns:
        delta_temp: float(), estimat af temperatur forskel i grader/min
    """
    if TEMP_LIST == []: #hvis der ikke er taget målinger endnu, så tager vi lige N i streg
        for each_measure in range(N_TEMP_MEASURES):
            Temp, _, _,_ = get_readouts()
            TEMP_LIST.append(Temp)
    
    # vi skal huske at opdatere listen (så vi altid kun gemmer de sidste N målinger)
    TEMP_LIST.pop(0) #vi fjerner den ældste måling
    TEMP_LIST.append(last_C_temp) # vi tilføjer den nyeste måling

    # nu checker vi lige at vi stadig har det rigtige antal målinger
    N = len(temp_list) 
    assert N == N_TEMP_MEASURES #antal målinger, N, skal gerne stemme overens med N_TEMP_MEASURES

    midpoint = N // 2
    first_half_temp = sum(temp_list[:midpoint]) / midpoint
    second_half_temp = sum(temp_list[midpoint:]) / (N - midpoint)
    delta_temp = second_half_temp - first_half_temp #dette mål er i grader per N/2 * INTERVAL_SECONDS sekunder
    interval_minutes = (N /(2*INTERVAL_HZ)) / 60 # konverter interval længde fra sekunder til minutter
    return delta_temp / interval_minutes #vi konverterer til grader / minut.


def update():
    global status, time_s, start_ms, Wh_bat, stop_reason
    # nu skal vi faktisk bruge målingerne til at styre batteriopladningen
    try:
        C_temp, I_bat, V_bat, V_charge = get_readouts()
        C_temp, I_bat, V_bat, V_charge = smooth_measures(C_temp, I_bat, V_bat, V_charge)
        d_temp = measure_d_temp(C_temp)
        pct_bat = 0
        #her skal vi måle oplade-tiden. 
        if time_s == 0:
            start_ms = ticks_ms() 
        new_time_s =  ticks_diff(ticks_ms(), start_ms) /1000
        time_delta = new_time_s - time_s
        
        if V_bat > EMPTY_V_BAT: #der mangler et eller flere batterier i opladeren. Den måler 8.6V
            status = "Indsaet batteri"
            stop_reason = ""
            start_ms = ticks_ms()   #genstart timer
            Wh_bat = 0              # nulstil Wh
            OPLADER_PWM.duty_u16(0) #stop opladning   
            
        if V_bat < EMPTY_V_BAT and C_temp<MAX_C_TEMP and d_temp<1: # først checke at der sidder batterier i
            if status == "FULDT OPLADET":
                pass #Vi gør ingenting, hvis vi før har været fuldt opladet
            else: #kan kun starte opladning hvis batteriet før har været tomt.
                status = "Oplader"
                OPLADER_PWM.duty_u16(int(MAX_OPLADE_DUTY_CYCLE))
                pct_bat = V_bat/MAX_V_BAT*100
            
        if C_temp>MAX_C_TEMP or d_temp>1 or (V_bat>MAX_V_BAT and V_bat<EMPTY_V_BAT):
            OPLADER_PWM.duty_u16(0) #stop opladning
            # vent 1 sekund og dobbelt-tjek igen
            sleep(1)
            C_temp, I_bat, V_bat, V_charge = get_readouts()
            if time_s > 300:
                if C_temp>MAX_C_TEMP or d_temp>1 or (V_bat>MAX_V_BAT and V_bat<EMPTY_V_BAT): #dobbelt-tjek at den har ladet i mindst 5 minutter
                    status = "FULDT OPLADET"
                    reasons = []
                    if C_temp > MAX_C_TEMP:
                        reasons.append("temperature")
                    if MAX_V_BAT < V_bat < EMPTY_V_BAT:
                        reasons.append("voltage")
                    if d_temp > 1:
                        reasons.append("temperature_rise")
                    stop_reason = "+".join(reasons)
                    pct_bat = 100
            
        # Log samme effekt og energi som i clean_data; afslutningsraekken har W=0.
        W = I_bat * V_charge if status == "Oplader" and I_bat != 0 else 0.0
        Wh_bat += (time_delta/3600)*W
        #opdater tiden
        time_s = new_time_s
        
    except KeyboardInterrupt: #CTRL+C input, hvis Pico er koblet til PC.
        OPLADER_PWM.duty_u16(0) #stop opladning
        print("Logging stopped.")
    except Exception as e:
        OPLADER_PWM.duty_u16(0) #stop opladning
        print(e)
        
    W = I_bat * V_charge if status == "Oplader" and I_bat != 0 else 0.0
    if status != "Oplader" or I_bat == 0:
        V_charge = float("nan")
    return status, C_temp, V_bat, V_charge, I_bat, Wh_bat, pct_bat, time_s, d_temp, stop_reason, W
