---- MODULE Atomico ----
EXTENDS Integers
CONSTANTS Inicial, Monto
VARIABLES saldo, a, b
vars == <<saldo, a, b>>
ASSUME Inicial >= 0 /\ Monto > 0

Init == saldo = Inicial /\ a = "pendiente" /\ b = "pendiente"

\* Actividad 2. Reemplaza TRUE por la condición para autorizar un pago.
PuedePagar == TRUE

ResolverA ==
    /\ a = "pendiente"
    /\ saldo' = IF PuedePagar THEN saldo - Monto ELSE saldo
    /\ a' = IF PuedePagar THEN "pagado" ELSE "rechazado"
    /\ UNCHANGED b

ResolverB ==
    /\ b = "pendiente"
    /\ saldo' = IF PuedePagar THEN saldo - Monto ELSE saldo
    /\ b' = IF PuedePagar THEN "pagado" ELSE "rechazado"
    /\ UNCHANGED a

Procesar == ResolverA \/ ResolverB
Final == a # "pendiente" /\ b # "pendiente"
Next == Procesar \/ (Final /\ UNCHANGED vars)
Spec == Init /\ [][Next]_vars
SaldoNoNegativo == saldo >= 0

\* Evita una solución que rechace solicitudes aunque haya fondos.
SinRechazoIndebido == (a = "rechazado" \/ b = "rechazado") => saldo < Monto

\* Actividad 3. Reemplaza TRUE por una hipótesis de equidad para Procesar.
SpecViva == Spec /\ TRUE
Atendidas == <>Final
====
