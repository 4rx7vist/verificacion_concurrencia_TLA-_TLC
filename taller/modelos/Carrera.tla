---- MODULE Carrera ----
EXTENDS Integers
CONSTANTS Inicial, Monto
VARIABLES saldo, a, b
vars == <<saldo, a, b>>
ASSUME Inicial >= 0 /\ Monto > 0

Init == saldo = Inicial /\ a = "pendiente" /\ b = "pendiente"

ValidarA ==
    /\ a = "pendiente"
    /\ a' = IF saldo >= Monto THEN "autorizado" ELSE "rechazado"
    /\ UNCHANGED <<saldo, b>>

ValidarB ==
    /\ b = "pendiente"
    /\ b' = IF saldo >= Monto THEN "autorizado" ELSE "rechazado"
    /\ UNCHANGED <<saldo, a>>

RetirarA ==
    /\ a = "autorizado"
    /\ saldo' = saldo - Monto
    /\ a' = "pagado"
    /\ UNCHANGED b

RetirarB ==
    /\ b = "autorizado"
    /\ saldo' = saldo - Monto
    /\ b' = "pagado"
    /\ UNCHANGED a

Final == /\ a \in {"pagado", "rechazado"}
         /\ b \in {"pagado", "rechazado"}

Next == ValidarA \/ ValidarB \/ RetirarA \/ RetirarB \/ (Final /\ UNCHANGED vars)
Spec == Init /\ [][Next]_vars
SaldoNoNegativo == saldo >= 0
====
