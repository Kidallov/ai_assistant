from sqlalchemy.orm import Session

from app.db.models import SupportTicket


def save_ticket(db: Session, thread_id: int, description: str) -> int:
    new_ticket = SupportTicket(thread_id=thread_id, description=description)

    db.add(new_ticket)
    db.flush()  # Отправляет накопленные изменения, но не фиксирует в БД

    return new_ticket.id
