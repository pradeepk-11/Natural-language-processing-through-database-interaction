"""Pydantic models for API requests and responses."""

from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from datetime import datetime


class QueryRequest(BaseModel):
    """Request model for /api/query endpoint."""
    query: str = Field(..., description="Natural language query")
    collection: Optional[str] = Field(None, description="Specific collection to query")
    explain: bool = Field(False, description="Include query explanation")
    timeout: int = Field(30, ge=1, le=300, description="Query timeout in seconds")
    limit: int = Field(100, ge=1, le=10000, description="Maximum documents to return")
    skip: int = Field(0, ge=0, description="Number of documents to skip")


class QueryMetadata(BaseModel):
    """Metadata for query response."""
    execution_time_ms: float
    documents_returned: int
    total_documents: int
    timestamp: datetime
    mongodb_query: Dict[str, Any]


class QueryExplanation(BaseModel):
    """Explanation of query interpretation."""
    natural_language_query: str
    intent: str
    confidence: float
    mongodb_equivalent: str
    entities_extracted: List[Dict[str, Any]]
    operations: List[str]


class QueryResponse(BaseModel):
    """Response model for /api/query endpoint."""
    success: bool
    data: List[Dict[str, Any]]
    metadata: QueryMetadata
    explanation: Optional[QueryExplanation] = None


class SchemaField(BaseModel):
    """Field information in schema."""
    type: str
    required: bool
    is_array: bool
    examples: List[Any] = []
    enum: Optional[List[Any]] = None


class CollectionSchemaInfo(BaseModel):
    """Information about a collection schema."""
    name: str
    document_count: int
    fields: Dict[str, SchemaField]
    indexes: List[Dict[str, Any]] = []


class SchemaResponse(BaseModel):
    """Response model for /api/schema endpoint."""
    success: bool
    data: List[CollectionSchemaInfo]
    timestamp: datetime


class ExplainRequest(BaseModel):
    """Request model for /api/explain endpoint."""
    query: str
    collection: Optional[str] = None


class ExplainResponse(BaseModel):
    """Response model for /api/explain endpoint."""
    success: bool
    explanation: Optional[QueryExplanation] = None
    error: Optional[str] = None


class HealthResponse(BaseModel):
    """Response model for /api/health endpoint."""
    status: str
    api: Dict[str, Any]
    database: Dict[str, Any]
    timestamp: datetime


class ErrorResponse(BaseModel):
    """Standard error response."""
    success: bool = False
    error: str
    error_code: str
    details: Optional[Dict[str, Any]] = None
    suggestion: Optional[str] = None
