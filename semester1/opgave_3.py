"""Opgave 3:

Opgavebeskrivelse: 
Tilføj metoder til energi konverterings koden (se vedhæftede fil), så man kan lægge energier i forskellige enheder sammen,

1) For at to objekter (a og b) kan lægges med '+' operatoren, kræver det at et af objekterne har en __add__(self,other) metode. Metoden på 'a' objektet kaldes med 'b' objektet som 'other'. 

Koden kan testes med nedenstående kode, tilføjet til koden:

Hint: Man kan teste om et objekt 'a' er i familie med vores klasser med 'isinstance(a,Joule)'.  
___

@charlesdgburns
"""

# Konvertering af energi enheder 
#
# Direkte en til en anden N(N-1)*2 (eks 5*4*2 = 40)
#
# Adapter pattern -> 5*2
#
# Ved at bruge klasser kan vi nøjes med at have konverterings formlerne i basisklasse

class Joule:
    konverterings_faktor = 1
    name = "J"

    def __init__(self,value) -> None:
        self.joule = value*self.konverterings_faktor
    
    @classmethod
    def convert_from_joule(cls,joule):
        obj = cls(joule/cls.konverterings_faktor)
        return obj

    def to_unit(self):
        return self.joule/self.konverterings_faktor

    def __add__(self,other):
        sum_in_joules = self.joule + other.joule
        return self.__class__(sum_in_joules/self.konverterings_faktor)
    
class WattHour(Joule):
    konverterings_faktor = 3600
    name = "Wh"

class BritishThermalUnit(Joule):
    konverterings_faktor = 1056
    name = "BTU"

class Calorie(Joule):
    konverterings_faktor = 4.2
    name = "cal"

class KiloWattHour(Joule):
    konverterings_faktor = 3_600_000
    name = "kWh"

class ElectronVolt(Joule):
    konverterings_faktor = 1.602e-19
    name = "eV"
    
# koden kan testes med nedenstående kode
# hvis man får en assertionError er der noget i koden der ikke virker

if __name__ == "__main__":
    wh = WattHour(1)
    BTU = BritishThermalUnit.convert_from_joule(wh.joule) #static method
    cal = Calorie.convert_from_joule(BTU.joule)
    kwh = KiloWattHour.convert_from_joule(cal.joule)
    assert BTU.to_unit() == wh.joule/BTU.konverterings_faktor, f"joule {BTU.joule}"
    assert BTU.joule == wh.joule, "Error BTU is not correct"
    assert cal.joule == wh.joule, "Error Cal is not correct"
    assert 3600.0 == wh.joule, "Error Wh is not correct"
    assert kwh.joule == wh.joule, "Error kWh is not correct"
    print("Step 1: clear")
    
    a = Calorie(4500)
    b = ElectronVolt(1000)
    c = a+b
    print(f"summen i kalorier: {c.to_unit()}")   
    
    print("Finished") 
    
