# Architecture & Design Document
## NLP Through Database Interaction

---

## 1. System Architecture Overview

### 1.1 High-Level Architecture Diagram
```
┌──────────────────────────────────────────────────────────────────┐
│                        CLIENT LAYER                              │
│                   (REST API Consumers)                           │
└────────────────────────┬─────────────────────────────────────────┘
                         │
┌────────────────────────▼─────────────────────────────────────────┐
│                   API GATEWAY LAYER                              │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  FastAPI Application                                     │   │
│  │  - Request Validation                                    │   │
│  │  - Authentication/Authorization                          │   │
│  │  - Rate Limiting                                         │   │
│  │  - Response Formatting                                   │   │
│  └─────────────────────────────────────────────────────────┘   │
└────────────────────────┬─────────────────────────────────────────┘
                         │
         ┌───────────────┼───────────────┐
         │               │               │
┌────────▼────┐  ┌──────▼────┐  ┌──────▼────┐
│   NLP       │  │  QUERY    │  │  SCHEMA   │
│   PIPELINE  │  │  EXECUTOR │  │  ANALYZER │
└────────┬────┘  └──────┬────┘  └──────┬────┘
         │               │              │
         └───────────────┼──────────────┘
                         │
┌────────────────────────▼─────────────────────────────────────────┐
│              INTEGRATION LAYER                                   │
│  ┌──────────────┐  ┌─────────────┐  ┌──────────────┐            │
│  │  LLM Client  │  │  MongoDB    │  │  Logger &    │            │
│  │              │  │  Client     │  │  Cache       │            │
│  └──────────────┘  └─────────────┘  └──────────────┘            │
└────────────────────────┬─────────────────────────────────────────┘
                         │
         ┌───────────────┼───────────────┐
         │               │               │
┌────────▼────┐  ┌──────▼────┐  ┌──────▼────┐
│   LLM       │  │ MongoDB   │  │ External  │
│   Provider  │  │ Database  │  │ Services  │
│ (OpenAI/    │  │           │  │ (logging) │
│  Claude)    │  │           │  │           │
└─────────────┘  └───────────┘  └───────────┘
```

### 1.2 Component Interaction Flow
```
User Query
    │
    ▼
┌─────────────────────────────────────────────────┐
│  API Layer (routes.py)                          │
│  - Parse request                                │
│  - Validate input                               │
│  - Authenticate user                            │
└────────────────┬────────────────────────────────┘
                 │
                 ▼
        ┌────────────────────┐
        │ NLP Pipeline       │
        │ (query_parser.py)  │
        │ - Tokenize         │
        │ - Parse entities   │
        │ - Classify intent  │
        └────────────┬───────┘
                     │
        ┌────────────▼──────────────┐
        │ Schema Analyzer           │
        │ (analyzer.py)             │
        │ - Introspect schema       │
        │ - Match entities to fields│
        │ - Detect types            │
        └────────────┬──────────────┘
                     │
        ┌────────────▼──────────────────┐
        │ Query Generator               │
        │ (mongo_generator.py)          │
        │ - Build query structure       │
        │ - Create aggregation pipeline │
        │ - Add optimizations           │
        └────────────┬──────────────────┘
                     │
        ┌────────────▼──────────────┐
        │ Query Validator           │
        │ (validators.py)           │
        │ - Validate syntax         │
        │ - Check security          │
        │ - Verify against schema   │
        └────────────┬──────────────┘
                     │
        ┌────────────▼──────────────┐
        │ Query Executor            │
        │ (mongo_client.py)         │
        │ - Execute query           │
        │ - Enforce timeout         │
        │ - Limit results           │
        └────────────┬──────────────┘
                     │
                     ▼
        ┌────────────────────┐
        │ Results            │
        │ - Format output    │
        │ - Include metadata │
        │ - Return to client │
        └────────────────────┘
```

---

## 2. Detailed Module Architecture

### 2.1 NLP Pipeline Module (`src/nlp/`)

#### 2.1.1 Query Parser (`query_parser.py`)
**Responsibility:** Convert natural language to structured intent and entities

**Key Methods:**
- `parse(query: str) -> ParsedQuery`
- `tokenize(query: str) -> List[Token]`
- `extract_entities(tokens: List[Token]) -> List[Entity]`
- `identify_intent(entities: List[Entity]) -> Intent`

**Data Structures:**
```python
class Token:
    text: str
    pos_tag: str  # Part of speech
    lemma: str
    confidence: float

class Entity:
    type: str  # field, value, operator, modifier
    text: str
    value: Any
    confidence: float

class ParsedQuery:
    original_query: str
    intent: str
    entities: List[Entity]
    operators: List[str]  # AND, OR, NOT
    confidence: float
```

#### 2.1.2 Intent Classifier (`intent_classifier.py`)
**Responsibility:** Classify query intent into database operations

**Supported Intents:**
- FIND: General search queries
- FILTER: Queries with conditions
- AGGREGATE: Sum, count, average, etc.
- SORT: Ordering queries
- DISTINCT: Unique value queries
- COUNT: Row count queries
- RANGE: Range-based queries

**Key Methods:**
- `classify(parsed_query: ParsedQuery) -> IntentClassification`
- `assign_confidence(intent: str) -> float`
- `handle_multi_intent(intents: List[str]) -> str`

**Data Structures:**
```python
class IntentClassification:
    primary_intent: str
    secondary_intents: List[str]
    confidence_score: float
    reasoning: str
    required_fields: List[str]
    optional_fields: List[str]
```

#### 2.1.3 Entity Extractor (`entity_extractor.py`)
**Responsibility:** Extract domain-specific entities from parsed queries

**Key Methods:**
- `extract_field_names(entities: List[Entity]) -> List[FieldReference]`
- `extract_values(entities: List[Entity]) -> List[Value]`
- `extract_operators(entities: List[Entity]) -> List[Operator]`
- `extract_temporal_expressions(tokens: List[Token]) -> List[TemporalExpr]`
- `match_field_to_schema(field_ref: FieldReference, schema: Schema) -> FieldMatch`

**Data Structures:**
```python
class FieldReference:
    original_name: str
    candidates: List[Tuple[str, float]]  # (field_name, confidence)
    matched_field: Optional[str]
    is_array: bool
    is_nested: bool

class Value:
    original_text: str
    detected_type: str  # string, number, date, boolean
    parsed_value: Any
    confidence: float

class Operator:
    type: str  # comparison, logical, arithmetic
    symbol: str  # >, <, =, >=, <=, !=, AND, OR, NOT
    confidence: float
```

---

### 2.2 Schema Analyzer Module (`src/schema_analyzer/`)

#### 2.2.1 Schema Analyzer (`analyzer.py`)
**Responsibility:** Introspect MongoDB database schema

**Key Methods:**
- `analyze_database() -> DatabaseSchema`
- `analyze_collection(collection_name: str) -> CollectionSchema`
- `detect_field_types(collection_name: str) -> Dict[str, FieldInfo]`
- `get_indexes(collection_name: str) -> List[Index]`
- `cache_schema() -> None`
- `refresh_schema() -> None`

**Data Structures:**
```python
class DatabaseSchema:
    database_name: str
    collections: List[CollectionSchema]
    last_updated: datetime
    metadata: Dict[str, Any]

class CollectionSchema:
    name: str
    document_count: int
    indexes: List[Index]
    fields: Dict[str, FieldInfo]
    sample_documents: List[Dict]

class FieldInfo:
    name: str
    type: str  # string, number, date, boolean, array, object
    is_required: bool
    is_array: bool
    nested_type: Optional[str]  # For nested objects/arrays
    value_constraints: Optional[Dict]  # min, max, enum, etc.
    examples: List[Any]

class Index:
    name: str
    fields: List[Tuple[str, int]]  # (field_name, direction)
    is_unique: bool
```

#### 2.2.2 Semantic Field Matcher (`semantic_matcher.py`)
**Responsibility:** Match user field references to actual database fields

**Key Methods:**
- `match_field(user_input: str, collection: CollectionSchema) -> FieldMatch`
- `get_fuzzy_matches(user_input: str, field_list: List[str]) -> List[FieldMatch]`
- `get_semantic_matches(user_input: str, field_list: List[str]) -> List[FieldMatch]`
- `rank_candidates(candidates: List[FieldMatch]) -> List[FieldMatch]`

**Matching Strategies:**
1. Exact match (100% confidence)
2. Case-insensitive match (95% confidence)
3. Substring match (80% confidence)
4. Fuzzy match - Levenshtein distance (variable confidence)
5. Semantic match - synonym/abbreviation handling (variable confidence)

**Data Structures:**
```python
class FieldMatch:
    user_input: str
    matched_field: str
    confidence_score: float
    match_type: str  # exact, fuzzy, semantic
    alternative_matches: List[Tuple[str, float]]
```

---

### 2.3 Query Generator Module (`src/query_generator/`)

#### 2.3.1 MongoDB Query Generator (`mongo_generator.py`)
**Responsibility:** Convert parsed intent and entities into MongoDB queries

**Key Methods:**
- `generate_query(intent: IntentClassification, entities: List[Entity], schema: CollectionSchema) -> MongoQuery`
- `build_filter(entities: List[Entity]) -> Dict`
- `build_projection(entities: List[Entity]) -> Dict`
- `build_sort(entities: List[Entity]) -> List[Tuple[str, int]]`
- `build_aggregation_pipeline(intent: IntentClassification) -> List[Dict]`

**Query Types:**
1. Simple Find Queries
   ```python
   db.collection.find(filter, projection).sort(...).limit(...)
   ```

2. Aggregation Pipelines
   ```python
   db.collection.aggregate([
       {$match: {...}},
       {$group: {...}},
       {$project: {...}},
       {$sort: {...}}
   ])
   ```

**Data Structures:**
```python
class MongoQuery:
    query_type: str  # find, aggregate
    collection_name: str
    filter: Dict  # for find or $match
    projection: Dict  # field selection
    sort: List[Tuple[str, int]]  # [(field, 1/-1)]
    limit: int
    skip: int
    aggregation_pipeline: Optional[List[Dict]]
    explanation: str
    optimization_notes: List[str]

class FilterCondition:
    field: str
    operator: str  # $eq, $ne, $gt, $gte, $lt, $lte, $in, $nin, $regex
    value: Any
    is_compound: bool  # For AND/OR conditions
    sub_conditions: Optional[List[FilterCondition]]
```

#### 2.3.2 Query Optimizer (`query_optimizer.py`)
**Responsibility:** Optimize generated queries for performance

**Optimization Strategies:**
- Reorder filter conditions (most selective first)
- Use indexes when available
- Eliminate redundant conditions
- Suggest projection to reduce data transfer
- Pipeline stage optimization

**Key Methods:**
- `optimize(query: MongoQuery, schema: CollectionSchema) -> MongoQuery`
- `reorder_filters(filters: Dict) -> Dict`
- `suggest_indexes(query: MongoQuery) -> List[str]`
- `calculate_estimated_cost(query: MongoQuery) -> float`

**Data Structures:**
```python
class OptimizationReport:
    original_cost: float
    optimized_cost: float
    improvements: List[str]
    suggested_indexes: List[str]
    estimated_improvement: float  # percentage
```

---

### 2.4 Query Execution Module (`src/database/`)

#### 2.4.1 MongoDB Client (`mongo_client.py`)
**Responsibility:** Execute validated queries safely

**Key Methods:**
- `execute(query: MongoQuery, timeout: int = 30) -> ExecutionResult`
- `validate_and_execute(query: MongoQuery) -> ExecutionResult`
- `set_timeout(seconds: int) -> None`
- `set_result_limit(limit: int) -> None`
- `get_connection_status() -> ConnectionStatus`
- `close() -> None`

**Data Structures:**
```python
class ExecutionResult:
    success: bool
    data: List[Dict]  # Query results
    document_count: int
    execution_time_ms: float
    query_used: str  # Actual MongoDB query
    warnings: List[str]
    errors: Optional[List[str]]
    metadata: Dict[str, Any]

class ConnectionStatus:
    connected: bool
    database: str
    collections_available: int
    last_checked: datetime
    error_message: Optional[str]
```

---

### 2.5 Query Validation Module (`src/utils/`)

#### 2.5.1 Query Validators (`validators.py`)
**Responsibility:** Validate queries before execution

**Validation Checks:**
1. **Syntax Validation**
   - Valid MongoDB operator syntax
   - Proper field references
   - Correct data types

2. **Security Validation**
   - No code injection attempts
   - No unauthorized operations
   - No modification operations in read-only mode

3. **Schema Validation**
   - Field exists in collection
   - Field type matches expected value type
   - Array operations on array fields only

4. **Performance Validation**
   - Estimated execution time < timeout
   - Result count < limit

**Key Methods:**
- `validate(query: MongoQuery, schema: CollectionSchema) -> ValidationResult`
- `check_syntax(query: MongoQuery) -> bool`
- `check_security(query: MongoQuery) -> bool`
- `check_schema_compatibility(query: MongoQuery, schema: CollectionSchema) -> bool`
- `check_performance(query: MongoQuery) -> bool`

**Data Structures:**
```python
class ValidationResult:
    is_valid: bool
    errors: List[ValidationError]
    warnings: List[ValidationWarning]
    suggestions: List[str]

class ValidationError:
    code: str
    message: str
    location: str  # Where in query error occurred
    severity: str  # critical, error, warning

class SecurityIssue:
    type: str  # injection, unauthorized_op, etc.
    description: str
    location: str
    recommendation: str
```

---

### 2.6 API Layer (`src/api/`)

#### 2.6.1 Route Handlers (`routes.py`)
**Responsibility:** Handle HTTP requests and coordinate system components

**Key Endpoints:**
1. **POST /api/query** - Submit natural language query
2. **GET /api/schema** - Get full database schema
3. **GET /api/schema/{collection}** - Get collection schema
4. **POST /api/explain** - Get query explanation
5. **GET /api/health** - Health check
6. **POST /api/history** - Query history (optional)

#### 2.6.2 Pydantic Models (`models.py`)
**Responsibility:** Define request/response data structures

**Key Models:**
```python
class QueryRequest:
    query: str
    collection: Optional[str]  # Specific collection or auto-detect
    explain: bool = False
    timeout: int = 30

class QueryResponse:
    success: bool
    data: List[Dict]
    metadata: QueryMetadata
    explanation: Optional[QueryExplanation]

class QueryMetadata:
    execution_time_ms: float
    documents_returned: int
    total_documents: int
    timestamp: datetime

class SchemaResponse:
    collections: List[CollectionInfo]
    last_updated: datetime

class ErrorResponse:
    error: str
    error_code: str
    details: Optional[Dict]
    suggestion: Optional[str]
```

---

## 3. Data Flow Diagrams

### 3.1 Query Processing Flow
```
┌─────────────────────┐
│  Raw User Query     │
│  "Show me all       │
│   active users      │
│   created today"    │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────────────────────────┐
│  NLP Parser                             │
│  - Tokenization                         │
│  - POS tagging                          │
│  - Dependency parsing                   │
│  Tokens: [show, me, active, users, ...] │
└──────────┬──────────────────────────────┘
           │
           ▼
┌────────────────────────────────────┐
│  Entity Extractor                  │
│  Entities:                         │
│  - field: "status" → "active"      │
│  - field: "createdAt" → today      │
│  - operators: AND                  │
└──────────┬─────────────────────────┘
           │
           ▼
┌────────────────────────────────────┐
│  Intent Classifier                 │
│  Intent: FIND                      │
│  Confidence: 0.95                  │
│  Primary Fields: [status,createdAt]│
└──────────┬─────────────────────────┘
           │
           ▼
┌────────────────────────────────────┐
│  Schema Analyzer                   │
│  Match fields to schema:           │
│  - "status" → users.status ✓       │
│  - "createdAt" → users.created ✓   │
│  Detect types: string, date        │
└──────────┬─────────────────────────┘
           │
           ▼
┌────────────────────────────────────┐
│  Query Generator                   │
│  MongoDB Query:                    │
│  db.users.find({                   │
│    status: "active",               │
│    created: {$gte: today}           │
│  })                                │
└──────────┬─────────────────────────┘
           │
           ▼
┌────────────────────────────────────┐
│  Query Validator                   │
│  ✓ Syntax valid                    │
│  ✓ Fields exist                    │
│  ✓ No security issues              │
│  ✓ Performance OK                  │
└──────────┬─────────────────────────┘
           │
           ▼
┌────────────────────────────────────┐
│  Query Optimizer                   │
│  Reorder conditions for efficiency │
│  Suggest indexes if needed         │
└──────────┬─────────────────────────┘
           │
           ▼
┌────────────────────────────────────┐
│  Execute Query                     │
│  Connect to MongoDB                │
│  Run query with timeout=30s        │
│  Enforce result limit=10000        │
└──────────┬─────────────────────────┘
           │
           ▼
┌────────────────────────────────────┐
│  Format Results                    │
│  - Convert to JSON                 │
│  - Add metadata                    │
│  - Include execution stats         │
└──────────┬─────────────────────────┘
           │
           ▼
┌────────────────────────────────────┐
│  Return to Client                  │
│  {                                 │
│    "success": true,                │
│    "data": [...documents...],      │
│    "metadata": {...}               │
│  }                                 │
└────────────────────────────────────┘
```

### 3.2 Schema Analysis Flow
```
┌──────────────────────────┐
│  Database Connection     │
└───────────┬──────────────┘
            │
            ▼
┌──────────────────────────┐
│  Get Collection Names    │
└───────────┬──────────────┘
            │
┌───────────┴────────────────────────────┐
│                                        │
▼                                        ▼
┌──────────────────────┐    ┌──────────────────────┐
│  For Each Collection │    │  Get Field Schema    │
└──────────────────────┘    └──────────────────────┘
                                       │
                    ┌──────────────────┴──────────────┬──────────────────┐
                    │                                 │                  │
                    ▼                                 ▼                  ▼
        ┌──────────────────────┐    ┌─────────────────────┐   ┌──────────────────┐
        │  Sample Documents    │    │  Analyze Field Types│   │  Extract Indexes │
        │  Get 100 documents   │    │  - Detect type      │   │  Get index info  │
        └──────────────────────┘    │  - Detect array     │   │  Store metadata  │
                    │               └─────────────────────┘   └──────────────────┘
                    │                        │
                    └────────────┬───────────┘
                                 │
                                 ▼
                    ┌──────────────────────────┐
                    │  Build Schema Structure  │
                    │  DatabaseSchema object   │
                    └──────────────┬───────────┘
                                   │
                                   ▼
                    ┌──────────────────────────┐
                    │  Cache Schema (in memory)│
                    │  Set expiration: 1 hour  │
                    └──────────────────────────┘
```

---

## 4. Design Patterns & Principles

### 4.1 Architectural Patterns

#### 4.1.1 Layered Architecture
- **API Layer:** HTTP request handling
- **Business Logic Layer:** Query parsing, generation, validation
- **Integration Layer:** Database and external service access
- **Data Layer:** MongoDB operations

#### 4.1.2 Pipeline Pattern
```
Input → [Parser] → [Analyzer] → [Generator] → [Validator] → [Executor] → Output
```

#### 4.1.3 Strategy Pattern
- Multiple matching strategies (exact, fuzzy, semantic)
- Multiple query generation strategies (find, aggregation)
- Multiple validation strategies (syntax, security, schema)

#### 4.1.4 Singleton Pattern
- Single database connection instance
- Single schema cache instance
- Single LLM client instance

#### 4.1.5 Factory Pattern
- Query creation based on intent
- Validator creation based on validation type

### 4.2 Design Principles

#### 4.2.1 SOLID Principles
- **S**ingle Responsibility: Each module has one reason to change
- **O**pen/Closed: Extensible without modification
- **L**iskov Substitution: Subtypes replaceable for base types
- **I**nterface Segregation: Small, focused interfaces
- **D**ependency Inversion: Depend on abstractions, not implementations

#### 4.2.2 DRY (Don't Repeat Yourself)
- Centralized validation logic
- Reusable query building utilities
- Common error handling

#### 4.2.3 KISS (Keep It Simple, Stupid)
- Simple, readable code
- Minimal external dependencies
- Clear function signatures

### 4.3 Separation of Concerns
```
Query Parsing       → Concerned with language structure
Entity Extraction   → Concerned with semantic meaning
Schema Analysis     → Concerned with database structure
Query Generation    → Concerned with MongoDB syntax
Validation          → Concerned with correctness
Execution           → Concerned with database operations
Formatting          → Concerned with output structure
```

---

## 5. Technology Integration Points

### 5.1 LLM Integration
**Purpose:** Enhanced NLP parsing and entity extraction

**Usage:**
- Fallback for complex query patterns
- Entity disambiguation
- Intent clarification

**Integration Method:**
```python
class LLMClient:
    def enhance_parsing(query: str) -> ParseResult
    def disambiguate_entities(entities: List[Entity]) -> List[Entity]
    def explain_query(query: MongoQuery) -> str
```

### 5.2 MongoDB Integration
**Purpose:** Database query execution

**Connection Management:**
- Connection pooling
- Automatic retry
- Connection timeout handling

**Query Execution:**
- Timeout enforcement
- Result limit enforcement
- Error handling and logging

### 5.3 Caching Layer
**Purpose:** Performance optimization

**Cached Data:**
- Database schema (1 hour TTL)
- Field matching results (24 hour TTL)
- Parsed query patterns (24 hour TTL)

**Cache Implementation:**
```python
class QueryCache:
    def get(key: str) -> Optional[Any]
    def set(key: str, value: Any, ttl: int = 3600) -> None
    def invalidate(pattern: str) -> None
    def clear() -> None
```

---

## 6. Security Architecture

### 6.1 Input Validation
```
Raw Input
    ↓
Sanitization (Remove dangerous characters)
    ↓
Validation (Check format and constraints)
    ↓
Authorization (Check permissions)
    ↓
Safe for Processing
```

### 6.2 Query Safety
- Read-only operations only
- No database modification
- Timeout enforcement (30s default)
- Result limit enforcement (10,000 docs default)
- Injection prevention through parameterized queries

### 6.3 API Security
- API key or JWT authentication
- Rate limiting per user
- HTTPS enforcement
- CORS configuration
- Audit logging of all queries

---

## 7. Error Handling & Logging

### 7.1 Error Hierarchy
```
Exception
├── NLPException
│   ├── ParsingError
│   ├── EntityExtractionError
│   └── IntentClassificationError
├── SchemaException
│   ├── SchemaAnalysisError
│   └── FieldMatchingError
├── QueryException
│   ├── GenerationError
│   ├── ValidationError
│   └── OptimizationError
├── ExecutionException
│   ├── ConnectionError
│   ├── TimeoutError
│   └── QueryExecutionError
└── ConfigException
    └── ConfigurationError
```

### 7.2 Logging Strategy
```
DEBUG   → Development details
INFO    → Important business events
WARNING → Potential issues
ERROR   → Processing failures
CRITICAL→ System failures
```

**Log Destinations:**
- Console (development)
- File (production)
- External service (monitoring)

---

## 8. Extensibility & Future Enhancement Points

### 8.1 Pluggable Components
- Alternative NLP engines
- Multiple LLM providers
- Custom validation rules
- Custom optimization strategies

### 8.2 Future Enhancements
- Support for SQL databases
- Multiple database connections
- Custom field alias mappings
- Query result caching
- Natural language result explanation
- ML-based optimization learning
