"""Personal workspace: notes, bookmarks, collections, annotations, tasks,
mind maps, notifications and the research library."""
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.core.logging import audit
from app.db.session import get_db
from app.models.library import Paper
from app.models.user import User
from app.models.workspace import (
    Annotation,
    Bookmark,
    Collection,
    MindMap,
    Note,
    TaskItem,
)
from app.schemas import (
    AnnotationCreate,
    CollectionCreate,
    MindMapCreate,
    NoteCreate,
    TaskItemCreate,
)

router = APIRouter(prefix="/workspace", tags=["workspace"])


def _paper_brief(db, pid: int) -> dict:
    p = db.get(Paper, pid)
    if p is None:
        return {"id": pid, "title": "Removed paper"}
    from app.services.serializers import paper_payload

    return paper_payload(db, p, with_related=False)


# ------------------------------- Notes ------------------------------------ #
@router.get("/notes")
def notes(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = (
        db.query(Note)
        .filter(Note.user_id == user.id)
        .order_by(Note.pinned.desc(), Note.updated_at.desc())
        .all()
    )
    return {"items": [{"id": n.id, "title": n.title, "content": n.content, "tags": n.tags or [], "pinned": n.pinned, "created_at": n.created_at.isoformat() if n.created_at else None} for n in rows]}


@router.post("/notes")
def create_note(body: NoteCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    note = Note(user_id=user.id, title=body.title, content=body.content, tags=body.tags, pinned=body.pinned)
    db.add(note)
    db.commit()
    db.refresh(note)
    return {"id": note.id, "title": note.title, "content": note.content, "tags": note.tags, "pinned": note.pinned}


@router.put("/notes/{note_id}")
def update_note(note_id: int, body: NoteCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    note = db.get(Note, note_id)
    if note is None or note.user_id != user.id:
        raise HTTPException(status_code=404, detail="Note not found")
    note.title = body.title
    note.content = body.content
    note.tags = body.tags
    note.pinned = body.pinned
    db.commit()
    return {"id": note.id, "title": note.title, "pinned": note.pinned}


@router.delete("/notes/{note_id}")
def delete_note(note_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    note = db.get(Note, note_id)
    if note is None or note.user_id != user.id:
        raise HTTPException(status_code=404, detail="Note not found")
    db.delete(note)
    db.commit()
    return {"ok": True}


# ---------------------------- Bookmarks ----------------------------------- #
@router.get("/bookmarks")
def bookmarks(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(Bookmark).filter(Bookmark.user_id == user.id).order_by(Bookmark.created_at.desc()).limit(60).all()
    return {"items": [{"id": b.id, "paper_id": b.paper_id, "created_at": b.created_at.isoformat() if b.created_at else None, "paper": _paper_brief(db, b.paper_id)} for b in rows]}


@router.post("/bookmarks")
def add_bookmark(paper_id: int, request: Request, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if db.get(Paper, paper_id) is None:
        raise HTTPException(status_code=404, detail="Paper not found")
    existing = db.query(Bookmark).filter(Bookmark.user_id == user.id, Bookmark.paper_id == paper_id).first()
    if existing is None:
        db.add(Bookmark(user_id=user.id, paper_id=paper_id))
        db.commit()
        audit(db, user.id, "workspace.bookmark", "paper", str(paper_id), {}, request.client.host if request.client else "")
    return {"ok": True}


@router.delete("/bookmarks/{paper_id}")
def remove_bookmark(paper_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    db.query(Bookmark).filter(Bookmark.user_id == user.id, Bookmark.paper_id == paper_id).delete()
    db.commit()
    return {"ok": True}


# --------------------------- Collections ---------------------------------- #
@router.get("/collections")
def collections(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(Collection).filter(Collection.user_id == user.id).order_by(Collection.created_at.desc()).all()
    return {
        "items": [
            {
                "id": c.id,
                "name": c.name,
                "description": c.description,
                "is_public": c.is_public,
                "paper_ids": c.paper_ids or [],
                "papers": [_paper_brief(db, pid) for pid in (c.paper_ids or [])[:12]],
                "created_at": c.created_at.isoformat() if c.created_at else None,
            }
            for c in rows
        ]
    }


@router.post("/collections")
def create_collection(body: CollectionCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    c = Collection(user_id=user.id, name=body.name, description=body.description, paper_ids=body.paper_ids)
    db.add(c)
    db.commit()
    db.refresh(c)
    return {"id": c.id, "name": c.name}


@router.post("/collections/{collection_id}/papers")
def add_to_collection(collection_id: int, paper_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    c = db.get(Collection, collection_id)
    if c is None or c.user_id != user.id:
        raise HTTPException(status_code=404, detail="Collection not found")
    ids = list(c.paper_ids or [])
    if paper_id not in ids:
        ids.append(paper_id)
        c.paper_ids = ids
        db.commit()
    return {"ok": True, "count": len(ids)}


@router.delete("/collections/{collection_id}/papers/{paper_id}")
def remove_from_collection(collection_id: int, paper_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    c = db.get(Collection, collection_id)
    if c is None or c.user_id != user.id:
        raise HTTPException(status_code=404, detail="Collection not found")
    c.paper_ids = [pid for pid in (c.paper_ids or []) if pid != paper_id]
    db.commit()
    return {"ok": True}


@router.delete("/collections/{collection_id}")
def delete_collection(collection_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    c = db.get(Collection, collection_id)
    if c is None or c.user_id != user.id:
        raise HTTPException(status_code=404, detail="Collection not found")
    db.delete(c)
    db.commit()
    return {"ok": True}


# --------------------------- Annotations ---------------------------------- #
@router.get("/annotations")
def annotations(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(Annotation).filter(Annotation.user_id == user.id).order_by(Annotation.created_at.desc()).limit(80).all()
    return {
        "items": [
            {
                "id": a.id,
                "paper_id": a.paper_id,
                "quote": a.quote,
                "note": a.note,
                "color": a.color,
                "position": a.position,
                "created_at": a.created_at.isoformat() if a.created_at else None,
                "paper": _paper_brief(db, a.paper_id),
            }
            for a in rows
        ]
    }


@router.post("/annotations")
def create_annotation(body: AnnotationCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if db.get(Paper, body.paper_id) is None:
        raise HTTPException(status_code=404, detail="Paper not found")
    a = Annotation(user_id=user.id, paper_id=body.paper_id, quote=body.quote, note=body.note, color=body.color, position=body.position)
    db.add(a)
    db.commit()
    db.refresh(a)
    return {"id": a.id}


@router.delete("/annotations/{annotation_id}")
def delete_annotation(annotation_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    a = db.get(Annotation, annotation_id)
    if a is None or a.user_id != user.id:
        raise HTTPException(status_code=404, detail="Annotation not found")
    db.delete(a)
    db.commit()
    return {"ok": True}


# ------------------------------- Tasks ------------------------------------ #
@router.get("/tasks")
def tasks(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(TaskItem).filter(TaskItem.user_id == user.id).order_by(TaskItem.created_at.desc()).all()
    return {"items": [{"id": t.id, "title": t.title, "done": t.done, "priority": t.priority, "due": t.due, "project": t.project, "created_at": t.created_at.isoformat() if t.created_at else None} for t in rows]}


@router.post("/tasks")
def create_task(body: TaskItemCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    t = TaskItem(user_id=user.id, title=body.title, priority=body.priority, due=body.due, project=body.project)
    db.add(t)
    db.commit()
    db.refresh(t)
    return {"id": t.id}


@router.put("/tasks/{task_id}")
def update_task(task_id: int, done: bool | None = None, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    t = db.get(TaskItem, task_id)
    if t is None or t.user_id != user.id:
        raise HTTPException(status_code=404, detail="Task not found")
    if done is not None:
        t.done = done
    db.commit()
    return {"ok": True, "done": t.done}


@router.delete("/tasks/{task_id}")
def delete_task(task_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    t = db.get(TaskItem, task_id)
    if t is None or t.user_id != user.id:
        raise HTTPException(status_code=404, detail="Task not found")
    db.delete(t)
    db.commit()
    return {"ok": True}


# ----------------------------- Mind maps ---------------------------------- #
@router.get("/mindmaps")
def mindmaps(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(MindMap).filter(MindMap.user_id == user.id).order_by(MindMap.updated_at.desc()).all()
    return {"items": [{"id": m.id, "title": m.title, "nodes": m.nodes or [], "edges": m.edges or [], "created_at": m.created_at.isoformat() if m.created_at else None} for m in rows]}


@router.post("/mindmaps")
def create_mindmap(body: MindMapCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    m = MindMap(user_id=user.id, title=body.title, nodes=body.nodes, edges=body.edges)
    db.add(m)
    db.commit()
    db.refresh(m)
    return {"id": m.id, "title": m.title}


@router.put("/mindmaps/{mindmap_id}")
def update_mindmap(mindmap_id: int, body: MindMapCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    m = db.get(MindMap, mindmap_id)
    if m is None or m.user_id != user.id:
        raise HTTPException(status_code=404, detail="Mind map not found")
    m.title = body.title
    m.nodes = body.nodes
    m.edges = body.edges
    db.commit()
    return {"ok": True}


@router.delete("/mindmaps/{mindmap_id}")
def delete_mindmap(mindmap_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    m = db.get(MindMap, mindmap_id)
    if m is None or m.user_id != user.id:
        raise HTTPException(status_code=404, detail="Mind map not found")
    db.delete(m)
    db.commit()
    return {"ok": True}


# ------------------------------ Library ----------------------------------- #
@router.get("/library")
def library(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    bookmarked = [b.paper_id for b in db.query(Bookmark).filter(Bookmark.user_id == user.id).all()]
    collected: dict[int, str] = {}
    for c in db.query(Collection).filter(Collection.user_id == user.id).all():
        for pid in (c.paper_ids or []):
            collected.setdefault(pid, c.name)
    paper_ids = list(dict.fromkeys(bookmarked + list(collected.keys())))[:60]
    papers = [db.get(Paper, pid) for pid in paper_ids]
    return {
        "items": [
            {**_paper_brief(db, p.id), "bookmarked": p.id in bookmarked, "collection": collected.get(p.id)}
            for p in papers if p is not None
        ]
    }
