import oplader
import display

def test_adc(name, adc)->tuple[bool,str]:
    try:
        value = adc.read_u16()
        if value <= value <= oplader.U16_MAX:
            msg = f'[OK], {name}, {value}'
            return True, msg
    except Exception as error: #fanger fejlbeskeden i adc.read_u16() funktionen
        msg = f'[ERR], {name}, {error}'
    return False, msg

    
def test_display()->tuple[bool,str]:
    """Test af display
    Args: 
        none
    Returns:
        Result: bool
        msg: str()"""
    try:
        display.initialize()
        return True, "[OK] display"
    except Exception as error: # fanger fejl i I2C() funcktionen
        return False, "[ERR] display: {}".format(error)
    
def run_tests()->tuple[bool,str]:
    test_list = [test_display(), 
                 test_adc("Temp", oplader.TEMP_ADC),
                 test_adc("Vbat", oplader.BAT_V_ADC),
                 test_adc("Ibat", oplader.BAT_I_ADC)]
    tests_passed = 0
    errors = ""
    for each_test in test_list:
        test_result, test_msg = each_test #hvert test outputter True/False, str()
        print(test_msg)
        tests_passed+=test_result # ligger nul eller 1 til.
        errors+=f"{test_msg}\n"
        test_status = f"[{tests_passed}/{len(test_list)}] tests pass"
        try:
            display.tests(test_status)
        except Exception as e:
            errors+=f"{e}\n"
            print(e)
    
    passed = True if tests_passed == len(test_list) else False
        
    return passed, errors
