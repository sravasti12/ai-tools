from datetime import datetime
from sqlalchemy import Column, String, Text, Boolean, DateTime, JSON
from sqlalchemy.orm import declarative_base

Base = declarative_base()

class Document(Base):
    __tablename__ = "documents"

    id = Column(String, primary_key=True, index=True)
    title = Column(String, nullable=False)
    source = Column(String, nullable=False)
    content = Column(Text, nullable=False)

    # Python attribute is doc_metadata, database column is still "metadata"
    doc_metadata = Column("metadata", JSON, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)

   

class SqlRequestLog(Base):
    __tablename__ = "sql_request_logs"

    id = Column(String, primary_key=True, index=True)
    question = Column(Text, nullable=False)
    sql = Column(Text, nullable=False)
    approved = Column(Boolean, default=False)
    executed = Column(Boolean, default=False)
    response = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
