import data
import oplader
import display
import run_tests


from utime import ticks_diff, ticks_ms, sleep

UPDATE_RATE_HZ = 1

data.delete_logs()
log = data.Logger()

# Først tester vi pins og displayet
passed, errors = run_tests.run_tests()
log.write_error(errors)

RUNNING = passed # vi starter opladning hvis vi har bestået tests.
while RUNNING:
    try: 
        status, C_temp, V_bat, I_bat, pct_bat, time_s = oplader.update()
        display.update(status, C_temp, V_bat, I_bat, pct_bat, time_s)
        sleep(1/UPDATE_RATE_HZ)
        
        if status == "FULDT OPLADET":
            RUNNING = False
    except Exception as e:
        print(e)
