"""
Opgave 1, EEH1PROG. 

Beskrivelse:

Et måleinstrument sender sine data via LoraWan (et trådløst data transmissions system) som en streng af hexadecimale værdier uden mellemrum feks.

' 1101222233334444555500206666666677777777889900200012ff1f4412ff1f3720030057010000 '

(den første værdi er '11' = 0x11 = 17 decimal)

Skriv et program der kan læse en sådan streng og aflevere en liste af (8 bit) måle værdier i decimal .

Man kan konverterer hexadecimale strenge til heltal (base 10) med funktionen 'int'
___

Kode skrevet på engelsk, med kommentarer skrevet på dansk.
@charlesdgburns
"""

def hex2decimal(hex_string:str)->list[int]:
    """Funktion der konverterer hexidecimale strenge til heltal (base 10)"""
    split_list = [hex_string[i:i+2] for i in range(0, len(hex_string), 2)] #opdel i to-cifrede strenge. Vi tager i som hver anden.
    decimal_list = [int(str(x), base=16) for x in split_list] #hexidecimal svarer til base 16. Input skal være string type.
    return decimal_list
    

if __name__ == "__main__":
    hex_string = '1101222233334444555500206666666677777777889900200012ff1f4412ff1f3720030057010000'
    decimal_values = hex2decimal(hex_string)
    print(decimal_values)
