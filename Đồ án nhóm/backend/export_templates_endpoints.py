"""
Export Templates Endpoints - Manage export templates and scheduled exports
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime, timezone
import json

from backend.db import get_db
from backend.models import ExportTemplate, ScheduledExport, User
from backend.auth import get_current_user

router = APIRouter(prefix="/export-templates", tags=["export-templates"])


class ExportTemplateOut(BaseModel):
    id: int
    name: str
    format: str
    fields: str
    filters: Optional[str]
    created_at: datetime
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True


class ExportTemplateCreate(BaseModel):
    name: str
    format: str  # json, csv, excel, pdf
    fields: List[str]  # Will be converted to JSON
    filters: Optional[dict] = None  # Will be converted to JSON


class ExportTemplateUpdate(BaseModel):
    name: Optional[str] = None
    format: Optional[str] = None
    fields: Optional[List[str]] = None
    filters: Optional[dict] = None


class ScheduledExportOut(BaseModel):
    id: int
    template_id: Optional[int]
    schedule: str
    email_recipients: Optional[str]
    enabled: bool
    last_run: Optional[datetime]
    next_run: Optional[datetime]
    created_at: datetime
    
    class Config:
        from_attributes = True


class ScheduledExportCreate(BaseModel):
    template_id: Optional[int] = None
    schedule: str  # cron expression
    email_recipients: Optional[List[str]] = None
    enabled: bool = True


class ScheduledExportUpdate(BaseModel):
    template_id: Optional[int] = None
    schedule: Optional[str] = None
    email_recipients: Optional[List[str]] = None
    enabled: Optional[bool] = None


@router.get("", response_model=List[ExportTemplateOut])
def get_templates(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all export templates for current user"""
    templates = db.query(ExportTemplate).filter(
        ExportTemplate.user_id == current_user.id
    ).order_by(ExportTemplate.created_at.desc()).offset(skip).limit(limit).all()
    
    return templates


@router.get("/{template_id}", response_model=ExportTemplateOut)
def get_template(
    template_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get a specific export template"""
    template = db.query(ExportTemplate).filter(
        ExportTemplate.id == template_id,
        ExportTemplate.user_id == current_user.id
    ).first()
    
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")
    
    return template


@router.post("", response_model=ExportTemplateOut)
def create_template(
    template_data: ExportTemplateCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new export template"""
    # Validate format
    if template_data.format not in ['json', 'csv', 'excel', 'pdf']:
        raise HTTPException(status_code=400, detail="Invalid format. Must be: json, csv, excel, or pdf")
    
    # Convert fields and filters to JSON strings
    fields_json = json.dumps(template_data.fields)
    filters_json = json.dumps(template_data.filters) if template_data.filters else None
    
    template = ExportTemplate(
        user_id=current_user.id,
        name=template_data.name,
        format=template_data.format,
        fields=fields_json,
        filters=filters_json
    )
    db.add(template)
    db.commit()
    db.refresh(template)
    
    return template


@router.put("/{template_id}", response_model=ExportTemplateOut)
def update_template(
    template_id: int,
    template_update: ExportTemplateUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update an export template"""
    template = db.query(ExportTemplate).filter(
        ExportTemplate.id == template_id,
        ExportTemplate.user_id == current_user.id
    ).first()
    
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")
    
    update_data = template_update.dict(exclude_unset=True)
    
    # Convert fields and filters to JSON if provided
    if 'fields' in update_data and update_data['fields']:
        update_data['fields'] = json.dumps(update_data['fields'])
    if 'filters' in update_data and update_data['filters']:
        update_data['filters'] = json.dumps(update_data['filters'])
    
    for key, value in update_data.items():
        setattr(template, key, value)
    
    template.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(template)
    
    return template


@router.delete("/{template_id}", response_model=dict)
def delete_template(
    template_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete an export template"""
    template = db.query(ExportTemplate).filter(
        ExportTemplate.id == template_id,
        ExportTemplate.user_id == current_user.id
    ).first()
    
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")
    
    db.delete(template)
    db.commit()
    
    return {"message": "Template deleted"}


# Scheduled Exports

@router.get("/scheduled", response_model=List[ScheduledExportOut])
def get_scheduled_exports(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    enabled: Optional[bool] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all scheduled exports for current user"""
    query = db.query(ScheduledExport).filter(
        ScheduledExport.user_id == current_user.id
    )
    
    if enabled is not None:
        query = query.filter(ScheduledExport.enabled == enabled)
    
    exports = query.order_by(ScheduledExport.created_at.desc()).offset(skip).limit(limit).all()
    return exports


@router.post("/scheduled", response_model=ScheduledExportOut)
def create_scheduled_export(
    export_data: ScheduledExportCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new scheduled export"""
    # Validate template if provided
    if export_data.template_id:
        template = db.query(ExportTemplate).filter(
            ExportTemplate.id == export_data.template_id,
            ExportTemplate.user_id == current_user.id
        ).first()
        if not template:
            raise HTTPException(status_code=404, detail="Template not found")
    
    # Convert email recipients to JSON
    email_json = json.dumps(export_data.email_recipients) if export_data.email_recipients else None
    
    # Calculate next_run (simplified - in production, use cron parser)
    # For now, set to 1 day from now as default
    next_run = datetime.now(timezone.utc)
    # TODO: Parse cron expression and calculate next_run
    
    scheduled_export = ScheduledExport(
        user_id=current_user.id,
        template_id=export_data.template_id,
        schedule=export_data.schedule,
        email_recipients=email_json,
        enabled=export_data.enabled,
        next_run=next_run
    )
    db.add(scheduled_export)
    db.commit()
    db.refresh(scheduled_export)
    
    return scheduled_export


@router.put("/scheduled/{export_id}", response_model=ScheduledExportOut)
def update_scheduled_export(
    export_id: int,
    export_update: ScheduledExportUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update a scheduled export"""
    scheduled_export = db.query(ScheduledExport).filter(
        ScheduledExport.id == export_id,
        ScheduledExport.user_id == current_user.id
    ).first()
    
    if not scheduled_export:
        raise HTTPException(status_code=404, detail="Scheduled export not found")
    
    update_data = export_update.dict(exclude_unset=True)
    
    # Convert email recipients to JSON if provided
    if 'email_recipients' in update_data and update_data['email_recipients']:
        update_data['email_recipients'] = json.dumps(update_data['email_recipients'])
    
    # Recalculate next_run if schedule changed
    if 'schedule' in update_data:
        # TODO: Parse cron and recalculate
        pass
    
    for key, value in update_data.items():
        setattr(scheduled_export, key, value)
    
    db.commit()
    db.refresh(scheduled_export)
    
    return scheduled_export


@router.delete("/scheduled/{export_id}", response_model=dict)
def delete_scheduled_export(
    export_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete a scheduled export"""
    scheduled_export = db.query(ScheduledExport).filter(
        ScheduledExport.id == export_id,
        ScheduledExport.user_id == current_user.id
    ).first()
    
    if not scheduled_export:
        raise HTTPException(status_code=404, detail="Scheduled export not found")
    
    db.delete(scheduled_export)
    db.commit()
    
    return {"message": "Scheduled export deleted"}

