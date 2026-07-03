from sqlalchemy.orm import Session
from app import models, schemas


def create_task(db: Session, task_data: schemas.TaskCreate) -> models.Task:
    task = models.Task(title=task_data.title, description=task_data.description)
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


def get_task(db: Session, task_id: int) -> models.Task | None:
    return db.query(models.Task).filter(models.Task.id == task_id).first()


def get_tasks(
    db: Session, skip: int = 0, limit: int = 20, is_done: bool | None = None
) -> list[models.Task]:
    query = db.query(models.Task)
    if is_done is not None:
        query = query.filter(models.Task.is_done == is_done)
    return query.offset(skip).limit(limit).all()


def update_task(
    db: Session, task_id: int, task_data: schemas.TaskUpdate
) -> models.Task | None:
    task = get_task(db, task_id)
    if not task:
        return None

    update_fields = task_data.model_dump(exclude_unset=True)
    for key, value in update_fields.items():
        setattr(task, key, value)

    db.commit()
    db.refresh(task)
    return task


def delete_task(db: Session, task_id: int) -> bool:
    task = get_task(db, task_id)
    if not task:
        return False
    db.delete(task)
    db.commit()
    return True