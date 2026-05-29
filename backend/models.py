from sqlalchemy import Column, String, Integer, DateTime
from sqlalchemy.dialects.postgresql import UUID
import uuid
from database import Base

class File(Base):
    __tablename__ = "files"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    original_name = Column(String(255), nullable=False)
    stored_name = Column(String(255), nullable=False)
    upload_time = Column(DateTime, nullable=False)
    expiry_time = Column(DateTime, nullable=False)
    download_count = Column(Integer, default=0)
