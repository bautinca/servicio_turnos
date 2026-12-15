# language: es
Característica: Solicitar un turno en la odontología
  Como paciente
  Quiero reservar un turno indicando mis datos, el día y el horario
  Para ser atendido en la odontología

  Reglas:
  - Se atiende de lunes a viernes, en tres horarios: mañana (10:00), tarde (16:00) y noche (20:00).
  - Los turnos se reservan con al menos un día de anticipación.
  - Cada horario puede ser tomado por un único paciente.
  - Un paciente (identificado por su email) solo puede tener un turno pendiente a la vez.

  Antecedentes:
    Dado que hoy es lunes 14/12/2026 a las 09:00

  Escenario: Un paciente reserva un turno disponible
    Cuando "Ana" "García" con email "ana@mail.com" solicita un turno para el 16/12/2026 a la tarde
    Entonces su turno queda confirmado para el miércoles 16/12/2026 a las 16:00

  Escenario: Solo se ofrecen los horarios libres del día
    Dado que "Luis" "Pérez" con email "luis@mail.com" tiene un turno el 16/12/2026 a la mañana
    Cuando "Ana" "García" con email "ana@mail.com" consulta los horarios del 16/12/2026
    Entonces los horarios disponibles son tarde y noche

  Escenario: No se puede reservar un horario que ya tomó otro paciente
    Dado que "Luis" "Pérez" con email "luis@mail.com" tiene un turno el 16/12/2026 a la tarde
    Cuando "Ana" "García" con email "ana@mail.com" solicita un turno para el 16/12/2026 a la tarde
    Entonces se le informa que "ese horario ya no está disponible"
    Y "ana@mail.com" no tiene turnos

  Escenario: Un paciente con un turno pendiente no puede sacar otro
    Dado que "Ana" "García" con email "ana@mail.com" tiene un turno el 16/12/2026 a la tarde
    Cuando "Ana" "García" con email "ana@mail.com" solicita un turno para el 17/12/2026 a la mañana
    Entonces se le informa que "ya tenés un turno pendiente"

  Escenario: Un paciente cuyo turno ya pasó puede sacar uno nuevo
    Dado que "Ana" "García" con email "ana@mail.com" tuvo un turno el 11/12/2026 a la mañana
    Cuando "Ana" "García" con email "ana@mail.com" solicita un turno para el 16/12/2026 a la noche
    Entonces su turno queda confirmado para el miércoles 16/12/2026 a las 20:00

  Esquema del escenario: Los turnos se reservan con al menos un día de anticipación
    Cuando "Ana" "García" con email "ana@mail.com" consulta los horarios del <fecha>
    Entonces se le informa que "al menos un día de anticipación"

    Ejemplos:
      | fecha      |
      | 14/12/2026 |
      | 11/12/2026 |

  Escenario: Se puede reservar a partir del día siguiente
    Cuando "Ana" "García" con email "ana@mail.com" solicita un turno para el 15/12/2026 a la mañana
    Entonces su turno queda confirmado para el martes 15/12/2026 a las 10:00

  Escenario: No se atiende los fines de semana
    Cuando "Ana" "García" con email "ana@mail.com" consulta los horarios del 19/12/2026
    Entonces se le informa que "solo se atiende de lunes a viernes"

  Escenario: Los datos del paciente son obligatorios
    Cuando un paciente envía sus datos sin email
    Entonces se le informa que "ingresá un email válido"
