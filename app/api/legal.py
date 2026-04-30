from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_admin
from app.models.models import LegalPage
from app.schemas.schemas import LegalPageCreate, LegalPageUpdate, LegalPageOut

router = APIRouter(prefix="/api/legal", tags=["legal"])


# ---- Public: Get all legal pages ----
@router.get("/", response_model=list[LegalPageOut])
def get_legal_pages(db: Session = Depends(get_db)):
    return db.query(LegalPage).all()


# ---- Public: Get legal page by slug ----
@router.get("/{slug}", response_model=LegalPageOut)
def get_legal_page(slug: str, db: Session = Depends(get_db)):
    page = db.query(LegalPage).filter(LegalPage.slug == slug).first()
    if not page:
        raise HTTPException(status_code=404, detail="Legal page not found")
    return page


# ---- Admin: Create legal page ----
@router.post("/", response_model=LegalPageOut)
def create_legal_page(data: LegalPageCreate, db: Session = Depends(get_db), admin=Depends(get_current_admin)):
    existing = db.query(LegalPage).filter(LegalPage.slug == data.slug).first()
    if existing:
        raise HTTPException(status_code=400, detail="Legal page with this slug already exists")
    page = LegalPage(**data.model_dump())
    db.add(page)
    db.commit()
    db.refresh(page)
    return page


# ---- Admin: Update legal page by slug ----
@router.put("/{slug}", response_model=LegalPageOut)
def update_legal_page(slug: str, data: LegalPageUpdate, db: Session = Depends(get_db), admin=Depends(get_current_admin)):
    page = db.query(LegalPage).filter(LegalPage.slug == slug).first()
    if not page:
        raise HTTPException(status_code=404, detail="Legal page not found")
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(page, key, value)
    db.commit()
    db.refresh(page)
    return page


# ---- Admin: Delete legal page ----
@router.delete("/{slug}")
def delete_legal_page(slug: str, db: Session = Depends(get_db), admin=Depends(get_current_admin)):
    page = db.query(LegalPage).filter(LegalPage.slug == slug).first()
    if not page:
        raise HTTPException(status_code=404, detail="Legal page not found")
    db.delete(page)
    db.commit()
    return {"detail": "Legal page deleted"}
