"""Opgave i uge 36.
Lav en "for" løkke, der kan udskrive Fibonacci sekvenser.

Fiboncacci sekvensen er defineret ved at man lægger de to foregående tal sammen.
Man starter sekvensen 1,1. Det næste tal er så 1+1=2, derefter 2+1=3, så 3+2=5, 5+3,...

Lav to variable n2 og n1 og sæt dem lig med 1.

derefter kommer en for løkke med en range funktion og i kode blokken summeres n2 og n1 og gemmes i en ny variabel. 
Derefter sættes n1 = n2 og n2 = den nye variable og n2 printes ud.

@charlesdgburns
"""

def fibonnaci_seq(n_numbers, n1=1, n2=1):
    number_list = [n1,n2]
    for i in range(n_numbers):
        n3 = n1+n2
        n1=n2
        n2=n3
        print(n2)
        number_list.append(n3)
    return number_list
        