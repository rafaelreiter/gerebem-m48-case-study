"""Regra de disponibilidade extraída do aprendizado do M48.

O exemplo é deliberadamente independente de interface e banco de dados.
Ele usa apenas valores fictícios e a biblioteca padrão do Python.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Iterable


@dataclass(frozen=True, slots=True)
class Appointment:
    """Intervalo ocupado na agenda de um profissional."""

    professional_id: str
    starts_at: datetime
    duration_minutes: int

    @property
    def ends_at(self) -> datetime:
        return self.starts_at + timedelta(minutes=self.duration_minutes)


def overlaps(start: datetime, end: datetime, appointment: Appointment) -> bool:
    """Retorna ``True`` quando dois intervalos compartilham algum tempo."""

    if end <= start:
        raise ValueError("O fim precisa ser posterior ao início.")
    return start < appointment.ends_at and end > appointment.starts_at


def available_slots(
    *,
    professional_id: str,
    day_start: datetime,
    day_end: datetime,
    service_minutes: int,
    step_minutes: int,
    appointments: Iterable[Appointment],
) -> list[datetime]:
    """Calcula horários livres sem consultar banco ou conhecer a interface."""

    if day_end <= day_start:
        raise ValueError("A jornada precisa terminar depois de começar.")
    if service_minutes <= 0 or step_minutes <= 0:
        raise ValueError("Duração e intervalo precisam ser positivos.")

    occupied = tuple(
        item for item in appointments if item.professional_id == professional_id
    )
    duration = timedelta(minutes=service_minutes)
    step = timedelta(minutes=step_minutes)
    cursor = day_start
    result: list[datetime] = []

    while cursor + duration <= day_end:
        slot_end = cursor + duration
        if not any(overlaps(cursor, slot_end, item) for item in occupied):
            result.append(cursor)
        cursor += step

    return result
