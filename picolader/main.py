import logger
import oplader
import display
import run_tests


from utime import ticks_diff, ticks_ms, sleep

UPDATE_RATE_HZ = 1

#logger.delete_logs()
log = logger.Logger()

# Først tester vi pins og displayet
passed, errors = run_tests.run_tests()
log.write_error(errors)
last_status = "Indsaet batteri"
RUNNING = passed # vi starter opladning hvis vi har bestået tests.
while RUNNING:
    try: 
        status, C_temp, V_bat, V_charge, I_bat, Wh_bat, pct_bat, time_s, d_temp, stop_reason, W = oplader.update()
        
        #Logging af data
        if last_status == "Indsaet batteri" and status=="Oplader":
            log.__init__() #start en ny opladningsfil
        display.update(status, C_temp, V_bat, I_bat, pct_bat, Wh_bat, time_s)
        if status == "Oplader" or (last_status == "Oplader" and status == "FULDT OPLADET"):
            log.write_data(time_s, C_temp, V_bat, V_charge, I_bat, Wh_bat, d_temp, status, stop_reason, W)

        last_status=status
        sleep(1/UPDATE_RATE_HZ)
        
    except Exception as e:
        log.write_error(e)
        print(e)
