"""
Base repository class with common CRUD operations and audit logging.
"""
from typing import TypeVar, Generic, Type, List, Optional, Dict, Any
from datetime import datetime
import json
from sqlalchemy.orm import Session
from prsnl_discount.prsnl_schema import Base, AuditLog

T = TypeVar('T', bound=Base)


class BaseRepository(Generic[T]):
    """Base repository with common CRUD operations and audit logging."""
    
    def __init__(self, model: Type[T], session: Session):
        self.model = model
        self.session = session
    
    def _serialize_payload(self, payload: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        """Serialize payload to JSON-compatible format."""
        if not payload:
            return None
        
        def serialize_value(v):
            if isinstance(v, datetime):
                return v.isoformat()
            elif hasattr(v, '__dict__'):
                return str(v)
            return v
        
        return {k: serialize_value(v) for k, v in payload.items()}
    
    def _log_audit(
        self,
        action: str,
        entity_type: str,
        entity_id: Optional[str] = None,
        actor: Optional[str] = None,
        payload_summary: Optional[Dict[str, Any]] = None,
        success: bool = True,
        error_message: Optional[str] = None
    ):
        """Log an audit entry for database operations."""
        try:
            # Build log details from payload and error
            log_details_parts = []
            if entity_type:
                log_details_parts.append(f"Entity: {entity_type}")
            if entity_id:
                log_details_parts.append(f"ID: {entity_id}")
            if payload_summary:
                serialized = self._serialize_payload(payload_summary)
                log_details_parts.append(f"Data: {json.dumps(serialized)}")
            if error_message:
                log_details_parts.append(f"Error: {error_message}")
            
            log_details = " | ".join(log_details_parts) if log_details_parts else None
            
            # Map to actual AuditLog schema columns
            audit = AuditLog(
                userid=None,  # Will be set by specific operations if needed
                action=action,
                agent=actor or "system",  # 'agent' column, not 'actor'
                status="success" if success else "error",  # 'status' column, not 'success' bool
                timestamp=datetime.utcnow(),  # 'timestamp' column, not 'created_at'
                log_details=log_details,  # 'log_details' column
                supervised_by=None,
                additional_info=None,
                ipaddress=None
            )
            self.session.add(audit)
            self.session.commit()
        except Exception as e:
            # Don't fail operations due to audit logging issues
            print(f"Audit logging failed: {str(e)}")
            self.session.rollback()  # Rollback only the audit log insert
    
    def get_by_id(self, entity_id: int) -> Optional[T]:
        """Get entity by ID."""
        return self.session.query(self.model).filter(self.model.id == entity_id).first()
    
    def get_all(self, limit: Optional[int] = None, offset: int = 0) -> List[T]:
        """Get all entities with optional pagination."""
        query = self.session.query(self.model).offset(offset)
        if limit:
            query = query.limit(limit)
        return query.all()
    
    def create(self, data: Dict[str, Any], actor: Optional[str] = None) -> T:
        """Create a new entity."""
        entity = self.model(**data)
        self.session.add(entity)
        self.session.commit()
        self.session.refresh(entity)
        
        # Get primary key - different entities have different PK names
        pk_value = None
        if hasattr(entity, 'id'):
            pk_value = str(entity.id)
        elif hasattr(entity, 'sku'):
            pk_value = str(entity.sku)
        elif hasattr(entity, 'user_id'):
            pk_value = str(entity.user_id)
        elif hasattr(entity, 'discount_id'):
            pk_value = str(entity.discount_id)
        elif hasattr(entity, 'payment_offers_id'):
            pk_value = str(entity.payment_offers_id)
        else:
            pk_value = str(entity)
        
        self._log_audit(
            action="create",
            entity_type=self.model.__tablename__,
            entity_id=pk_value,
            actor=actor,
            payload_summary=data
        )
        
        return entity
    
    def update(self, entity_id: int, data: Dict[str, Any], actor: Optional[str] = None) -> Optional[T]:
        """Update an entity by ID."""
        entity = self.get_by_id(entity_id)
        if not entity:
            return None
        
        for key, value in data.items():
            if hasattr(entity, key):
                setattr(entity, key, value)
        
        self.session.commit()
        self.session.refresh(entity)
        
        self._log_audit(
            action="update",
            entity_type=self.model.__tablename__,
            entity_id=str(entity_id),
            actor=actor,
            payload_summary=data
        )
        
        return entity
    
    def delete(self, entity_id: int, actor: Optional[str] = None) -> bool:
        """Delete an entity by ID."""
        entity = self.get_by_id(entity_id)
        if not entity:
            return False
        
        self.session.delete(entity)
        self.session.commit()
        
        self._log_audit(
            action="delete",
            entity_type=self.model.__tablename__,
            entity_id=str(entity_id),
            actor=actor
        )
        
        return True
