"""pytest configuration and fixtures."""

import pytest
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))


@pytest.fixture
def sample_parsed_query():
    """Fixture providing a sample parsed query."""
    from src.nlp.query_parser import ParsedQuery, Token, Entity
    
    tokens = [
        Token(text="show", normalized="show", pos_tag="VB", lemma="show", position=0, confidence=1.0),
        Token(text="all", normalized="all", pos_tag="DT", lemma="all", position=1, confidence=1.0),
        Token(text="users", normalized="users", pos_tag="NNS", lemma="user", position=2, confidence=1.0),
    ]
    
    entities = [
        Entity(type="ACTION", text="show", value="list", confidence=0.95, position=0),
        Entity(type="FIELD", text="users", value="users", confidence=0.90, position=2),
    ]
    
    return ParsedQuery(
        original_query="show all users",
        normalized_query="show all users",
        tokens=tokens,
        entities=entities,
        confidence=0.95,
        parsing_time_ms=45.5,
        errors=[]
    )


@pytest.fixture
def sample_schema():
    """Fixture providing a sample database schema."""
    from src.schema_analyzer.analyzer import DatabaseSchema, CollectionSchema, FieldInfo, Index
    from datetime import datetime
    
    field_info = {
        "_id": FieldInfo(
            name="_id",
            type="ObjectId",
            is_required=True,
            is_array=False,
            nested_type=None,
            value_constraints={},
            examples=["507f1f77bcf86cd799439011"],
            frequency=1.0
        ),
        "name": FieldInfo(
            name="name",
            type="string",
            is_required=True,
            is_array=False,
            nested_type=None,
            value_constraints={},
            examples=["John Doe", "Jane Smith"],
            frequency=1.0
        ),
        "status": FieldInfo(
            name="status",
            type="string",
            is_required=True,
            is_array=False,
            nested_type=None,
            value_constraints={"enum": ["active", "inactive", "pending"]},
            examples=["active", "inactive"],
            frequency=1.0
        ),
    }
    
    collection_schema = CollectionSchema(
        name="users",
        document_count=1250,
        indexes=[
            Index(name="_id_", fields=[("_id", 1)], is_unique=True, is_sparse=False),
            Index(name="status_1", fields=[("status", 1)], is_unique=False, is_sparse=False),
        ],
        fields=field_info,
        sample_documents=[],
        sample_size=0,
        average_doc_size_bytes=256
    )
    
    return DatabaseSchema(
        database_name="test_db",
        collections=[collection_schema],
        last_updated=datetime.now(),
        analysis_time_ms=120.0
    )
