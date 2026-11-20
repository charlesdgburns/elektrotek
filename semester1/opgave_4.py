""" Opgave 4:

Opgavebeskrivelse:
og så man kan skrive energi enheder i f-strings.

Vores energi klasser skal også kunne udskrives og oprettes fra et andet energi objekt

1) For at kunne bruge et objekt i en f-string skal objektet have en __repr__ metode, der returner en streng representation af objektet (f.eks 'a = WattHour(1); print(f"{a}")' kunne udskrive : "1 Wh"

2) Endelig skal konstruktoren kunne modtage en subklasse af Joule klassen, så man kan skrive "b = Calorie(a)" (man skal stadig kunne skrive Calorie(120.3).


Hvis man gerne vil teste om et objekt er et tal kan importere 'Number' fra 'number' (from numbers import Number) og teste med 'isinstance(a,Number)'

___

Opgaven er fortsat med kode fra opgave 3

@charlesdgburns

"""

class Joule:
    konverterings_faktor = 1
    name = "J"

    def __init__(self,value_or_class) -> None:
        if hasattr(value_or_class, "joule"):
            self.joule = value_or_class.joule #modtag klasser;
        else:
            self.joule = value_or_class*self.konverterings_faktor
        
    @classmethod
    def convert_from_joule(cls,joule):
        obj = cls(joule/cls.konverterings_faktor)
        return obj

    def to_unit(self):
        return self.joule/self.konverterings_faktor

    def __add__(self,other):
        sum_in_joules = self.joule + other.joule
        return self.__class__(sum_in_joules/self.konverterings_faktor)
    
    def __repr__(self):
        return f'{self.to_unit()} {self.name}'
        
    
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
    print("Opgave 2: clear")
    
    a = Calorie(4500)
    b = ElectronVolt(1000)
    c = a+b
    print(f"summen i kalorier: {c.to_unit()}")   
    
    print("Opgave 3: clear")


    a = WattHour(200)
    b = Calorie(a) 
    print(f"Kalorie indholdet i {a} er {b}") #udskriver "Kalorie indholdet i 200.00 Wh er 171428.57 cal"
            
    print("Opgave 4: clear")
    
    
