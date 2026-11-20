"""Opgave 2:

Beskrivelse: Energikonvertering.

Der er igennem tiderne blevet brugt mange forskellige måleenheder for energi.

Der skal skrives et program der gør det muligt at konvertere mellem de forskellige energi enheder (J,kWh,BTU,eV).

Lav klasser der kan udføre konverteringerne mellem de forskellige enheder.

Alle klasser konverterer fra og til Joule. Hvis man ønsker at konvertere fra BTU til eV, konverterer man BTU værdien til Joule og denne Joule værdi konverteres så til eV. Ved at have en fælles enhed alle konverterer fra og til er det nemt at tilføje en ny enhed.

___

Kode skrevet på engelsk, med kommentarer på dansk

@charlesdgburns

"""

# for at være helt 100% ærlig, så forstår jeg ikke hvorfor dette skal gøres som klasser. Men ok.
# jeg laver én parent class som har funktionen convert_from_joule og regner det ud fra nuværende unit.

#at konvertere kræver i virkeligheden bare at gange eller dividere med et tal. Dem gemmer vi her:
def joule_per_unit(unit):
        if unit == 'J':
            return 1
        if unit == 'Wh':
            return 3.6e3
        if unit == 'kWh':
            return 3.6e6
        if unit == "BTU":
            return 1055.06
        if unit== 'cal':
            return 4.184016447304
        if unit == 'eV':
            return 1.602182863156077389e-19

class Energy():
    """En hovedklasse, med attributes .UNIT, .measure, .joule
    .UNIT:str - f.eks "J", den enhed som .measure er målt i.
    .measure:float - f.eks. 1.0, det mål der er taget i enheden .UNIT.
    .joule: float - f.eks. 1.0, en float værdi der svarer til målet i joules."""
    UNIT = "J" #vi skaber en subclass per-enhed. default til Joule.
    def __init__(self, measure:int):
        assert self.UNIT in ["J","Wh","kWh","BTU","cal", "eV"]; "unit must be one of 'J', 'Wh','kWh','BTU', 'cal', or 'eV' "
        self.measure = measure
        self.joule = self.joule()
        
    def joule(self):
        return self.measure*joule_per_unit(self.UNIT)
    
    def __str__(self) -> str:
        #vi vil gerne sørge for, at når man printer en klasse, så giver den et tal og ikke objekt string.
        return f'{self.measure:_}' #:_ sørger formattering, e.g. 1_000 i stedet for 1000
    
    @classmethod #her er brugt class method i stedet for static method. Dette gør definitionen af sub-klasser nemmere.
    #funktionen kan stadig kaldes uden at skulle "instantiate" en sub-klasse.
    def convert_from_joule(cls, joule):
        joule_to_unit_measure = joule/joule_per_unit(cls.UNIT)
        return cls(joule_to_unit_measure) #returnerer en klasse, ikke bare selve tallet.
    @classmethod  
    def convert_from(cls, energy_class):
        "Konverter fra enhver energy subklasse til den 'nuværende' subklasse."
        return cls.convert_from_joule(energy_class.joule)
    
        
        
class Joule(Energy):
    UNIT = "J"
    def __init__(self, measure=1):
            super().__init__(measure=measure)
            
class WattHour(Energy):
    UNIT = "Wh"
    def __init__(self, measure=1):
        super().__init__(measure=measure)
        
class KiloWattHour(Energy):
    UNIT = "kWh"
    def __init__(self, measure=1):
        super().__init__(measure=measure)
            
class BritishThermalUnit(Energy):
    UNIT = "BTU"
    def __init__(self, measure=1):
        super().__init__(measure=measure)
    
class Calorie(Energy):
    UNIT = "cal"
    def __init__(self, measure=1):
        super().__init__(measure=measure)


# hvis man får en assertionError er der noget i koden der ikke virker

if __name__ == "__main__":
    j = Joule(3600*1000)
    kwh = KiloWattHour.convert_from(j)
    print(f"{j} Joule er {kwh} kWh") # "3_600_000 Joule er 1.0 kWh"

    
    wh = WattHour(1) 
    BTU = BritishThermalUnit.convert_from_joule(wh.joule) #static method
    cal = Calorie.convert_from_joule(BTU.joule)
    kwh = KiloWattHour.convert_from_joule(cal.joule)
    #assert BTU.to_unit() == 3600/BTU.rate, f"joule {BTU.joule}" Denne assertion er ikke til at forstå. Funktionerne .to_unit() og .rate er ikke en del af opgavebeskrivelsen.
    assert BTU.joule == wh.joule, "Error BTU is not correct"
    assert cal.joule == wh.joule, "Error Cal is not correct"
    assert 3600.0 == wh.joule, "Error Wh is not correct"
    assert kwh.joule == wh.joule, "Error kWh is not correct"
    print("Finished")   