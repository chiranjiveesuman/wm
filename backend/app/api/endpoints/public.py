from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, EmailStr
from typing import Optional
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.setting import LandingPageContent, ContactMessage, SiteSetting


class ContactSubmitRequest(BaseModel):
    name: str
    email: EmailStr
    subject: Optional[str] = None
    message: str

router = APIRouter(prefix="/api", tags=["Public"])

@router.get("/landing-page")
def get_landing_page(db: Session = Depends(get_db)):
    contents = db.query(LandingPageContent).all()
    settings = db.query(SiteSetting).all()
    result = {}
    for c in contents:
        if c.section not in result:
            result[c.section] = {}
        result[c.section][c.key] = c.value
    site_config = {}
    for s in settings:
        site_config[s.key] = s.value
    return {
        "content": result,
        "settings": site_config
    }

@router.post("/contact")
def submit_contact(data: ContactSubmitRequest, db: Session = Depends(get_db)):
    msg = ContactMessage(
        name=data.name,
        email=data.email,
        subject=data.subject or "",
        message=data.message,
    )
    db.add(msg)
    db.commit()
    return {"message": "Message sent successfully"}

@router.get("/templates/flow")
def get_flow_templates(db: Session = Depends(get_db)):
    from app.models.flow import Flow
    templates = db.query(Flow).filter(Flow.is_template == True).all()
    return [{
        "id": f.id, "name": f.name, "description": f.description,
        "nodes": f.nodes, "edges": f.edges
    } for f in templates]
