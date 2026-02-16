# Technical Specifications
## NLP Through Database Interaction

---

## 1. Module Specifications

### 1.1 NLP Module

#### 1.1.1 Query Parser (`src/nlp/query_parser.py`)

**Purpose:** Parse natural language queries into structured tokens and entities

**Class Definition:**
```python
class QueryParser:
    """
    Parses natural language queries using NLTK and custom patterns.
    
    Attributes:
        tokenizer: NLTK sentence and word tokenizer
        lemmatizer: NLTK lemmatizer for normalization
        pos_tagger: NLTK POS tagger
        confidence_threshold: Minimum confidence for entity inclusion (default: 0.5)
    """
    
    def __init__(self, confidence_threshold: float = 0.5):
        """Initialize the query parser with necessary components."""
        
    def parse(self, query: str) -> ParsedQuery:
        """
        Parse a natural language query.
        
        Args:
            query: Natural language query string
            
        Returns:
            ParsedQuery object containing tokens, entities, and intent
            
        Raises:
            ParsingError: If parsing fails
        """
        
    def tokenize(self, query: str) -> List[Token]:
        """
        Tokenize query into words and sentences.
        
        Args:
            query: Query string
            
        Returns:
            List of Token objects
        """
        
    def _normalize_text(self, text: str) -> str:
        """Remove special characters, convert to lowercase, etc."""
        
    def _extract_entities(self, tokens: List[Token]) -> List[Entity]:
        """Extract entities from tokens using pattern matching."""
        
    def _calculate_confidence(self, entity: Entity) -> float:
        """Calculate confidence score for entity extraction."""
```

**Data Structures:**
```python
class Token:
    """Represents a single token from the query."""
    text: str                    # Original text
    normalized: str              # Normalized version
    pos_tag: str                # Part of speech tag (NN, VB, JJ, etc.)
    lemma: str                  # Lemmatized form
    position: int               # Position in query
    confidence: float           # Confidence in tokenization (0-1)

class ParsedQuery:
    """Result of parsing a natural language query."""
    original_query: str         # Original query text
    normalized_query: str       # Normalized query
    tokens: List[Token]         # Tokenized query
    entities: List[Entity]      # Extracted entities
    confidence: float           # Overall parsing confidence
    parsing_time_ms: float      # Time taken to parse
    errors: List[str]           # Parsing errors/warnings
```

**Algorithm:**
```
1. Normalize input (lowercase, remove extra spaces)
2. Sentence tokenization
3. Word tokenization
4. POS tagging
5. Lemmatization
6. Entity extraction using patterns
7. Calculate confidence scores
8. Return ParsedQuery
```

**Test Cases:**
```python
def test_simple_query():
    parser = QueryParser()
    result = parser.parse("Show me all users")
    assert len(result.tokens) > 0
    assert result.confidence > 0.8

def test_complex_query():
    parser = QueryParser()
    result = parser.parse("Find active users created after 2024-01-01 with score > 90")
    assert any(e.type == "field" for e in result.entities)
    assert any(e.type == "operator" for e in result.entities)

def test_special_characters():
    parser = QueryParser()
    result = parser.parse("Users with email@gmail.com")
    assert any("email" in e.text.lower() for e in result.entities)

def test_malformed_query():
    parser = QueryParser()
    with pytest.raises(ParsingError):
        parser.parse("")
```

---

#### 1.1.2 Intent Classifier (`src/nlp/intent_classifier.py`)

**Purpose:** Classify parsed queries into database operation intents

**Class Definition:**
```python
class IntentClassifier:
    """
    Classifies query intent into database operations.
    
    Supported intents:
    - FIND: General data retrieval
    - FILTER: Conditional data retrieval
    - AGGREGATE: Aggregation operations
    - COUNT: Count documents
    - DISTINCT: Get distinct values
    - SORT: Ordering queries
    - RANGE: Range-based queries
    """
    
    INTENTS = {
        "FIND": ["show", "get", "list", "retrieve", "display"],
        "FILTER": ["where", "with", "having", "matching"],
        "COUNT": ["count", "how many", "total", "number of"],
        "AGGREGATE": ["sum", "average", "avg", "total", "group", "max", "min"],
        "DISTINCT": ["unique", "distinct", "different", "various"],
        "SORT": ["order", "sort", "arrange", "by"],
        "RANGE": ["between", "from", "to", "range"],
    }
    
    def __init__(self):
        """Initialize classifier with intent patterns."""
        
    def classify(self, parsed_query: ParsedQuery) -> IntentClassification:
        """
        Classify query intent.
        
        Args:
            parsed_query: ParsedQuery object from parser
            
        Returns:
            IntentClassification with primary and secondary intents
            
        Raises:
            ClassificationError: If classification fails
        """
        
    def _match_patterns(self, tokens: List[Token]) -> Dict[str, float]:
        """Match tokens against intent patterns, return confidence scores."""
        
    def _resolve_multi_intent(self, intents: Dict[str, float]) -> str:
        """Resolve multiple matched intents to primary intent."""
        
    def _assign_confidence(self, intent: str, matches: int) -> float:
        """Assign confidence score to intent classification."""
```

**Data Structures:**
```python
class IntentClassification:
    """Result of intent classification."""
    primary_intent: str         # Main intent (FIND, FILTER, etc.)
    secondary_intents: List[str] # Other detected intents
    confidence_score: float     # Confidence (0-1)
    reasoning: str              # Explanation of classification
    required_fields: List[str]  # Fields that must be present
    optional_fields: List[str]  # Fields that may be present
    classification_time_ms: float
```

**Algorithm:**
```
1. Extract tokens from ParsedQuery
2. For each intent, match tokens against patterns
3. Calculate confidence for each intent
4. Select primary intent (highest confidence)
5. Identify secondary intents (threshold > 0.5)
6. Determine required/optional fields
7. Return IntentClassification
```

---

#### 1.1.3 Entity Extractor (`src/nlp/entity_extractor.py`)

**Purpose:** Extract field names, values, and operators from queries

**Class Definition:**
```python
class EntityExtractor:
    """
    Extracts domain-specific entities from parsed queries.
    
    Entity types:
    - FIELD: Database field references
    - VALUE: Literal values
    - OPERATOR: Comparison/logical operators
    - TEMPORAL: Date/time expressions
    - MODIFIER: Query modifiers (LIMIT, SORT, etc.)
    """
    
    # Pattern definitions for entity recognition
    FIELD_PATTERNS = [...]
    VALUE_PATTERNS = [...]
    OPERATOR_PATTERNS = [...]
    TEMPORAL_PATTERNS = [...]
    
    def __init__(self, schema: Optional[DatabaseSchema] = None):
        """Initialize with optional schema for field matching."""
        
    def extract(self, parsed_query: ParsedQuery) -> List[Entity]:
        """
        Extract entities from parsed query.
        
        Args:
            parsed_query: ParsedQuery from parser
            
        Returns:
            List of extracted Entity objects
        """
        
    def extract_fields(self, tokens: List[Token]) -> List[FieldReference]:
        """Extract field name references."""
        
    def extract_values(self, tokens: List[Token]) -> List[Value]:
        """Extract literal values (strings, numbers, dates)."""
        
    def extract_operators(self, tokens: List[Token]) -> List[Operator]:
        """Extract operators (>, <, =, AND, OR, etc.)."""
        
    def extract_temporal_expressions(self, tokens: List[Token]) -> List[TemporalExpr]:
        """Extract date/time expressions."""
        
    def match_field_to_schema(self, field_ref: FieldReference) -> FieldMatch:
        """Match extracted field to actual schema field."""
```

**Data Structures:**
```python
class Entity:
    """Generic entity representation."""
    type: str                   # FIELD, VALUE, OPERATOR, TEMPORAL, MODIFIER
    text: str                   # Original text
    value: Any                  # Parsed value
    confidence: float           # Extraction confidence
    position: int               # Position in tokens
    metadata: Dict[str, Any]    # Additional info

class FieldReference:
    """Reference to a database field."""
    original_name: str          # As mentioned in query
    candidates: List[Tuple[str, float]]  # Matched fields + confidence
    matched_field: Optional[str] # Final matched field
    is_array: bool              # Is array field
    is_nested: bool             # Is nested field

class Value:
    """Extracted literal value."""
    original_text: str
    detected_type: str          # string, number, date, boolean
    parsed_value: Any
    confidence: float

class Operator:
    """Extracted operator."""
    type: str                   # comparison, logical, arithmetic
    symbol: str                 # >, <, =, AND, OR, etc.
    confidence: float
```

---

### 1.2 Schema Analyzer Module

#### 1.2.1 Database Schema Analyzer (`src/schema_analyzer/analyzer.py`)

**Purpose:** Introspect MongoDB database schema

**Class Definition:**
```python
class DatabaseSchemaAnalyzer:
    """
    Analyzes MongoDB database schema through introspection.
    
    Attributes:
        mongo_client: MongoClient instance
        cache: In-memory schema cache with TTL
        sampling_size: Number of documents to sample
        cache_ttl_seconds: Cache time-to-live
    """
    
    def __init__(self, mongo_client: MongoClient, cache_ttl: int = 3600):
        """Initialize analyzer with database connection."""
        
    def analyze_database(self) -> DatabaseSchema:
        """
        Analyze entire database schema.
        
        Returns:
            DatabaseSchema with all collections
        """
        
    def analyze_collection(self, collection_name: str) -> CollectionSchema:
        """
        Analyze single collection schema.
        
        Args:
            collection_name: Name of collection
            
        Returns:
            CollectionSchema with field information
        """
        
    def detect_field_types(self, collection_name: str) -> Dict[str, FieldInfo]:
        """
        Detect field types by sampling documents.
        
        Algorithm:
        1. Sample N documents from collection
        2. For each field, analyze values
        3. Detect primary type and variance
        4. Detect cardinality (required, optional, array)
        
        Returns:
            Dict mapping field names to FieldInfo
        """
        
    def get_indexes(self, collection_name: str) -> List[Index]:
        """Get all indexes for collection."""
        
    def cache_schema(self) -> None:
        """Cache current schema in memory."""
        
    def refresh_schema(self, force: bool = False) -> DatabaseSchema:
        """
        Refresh schema analysis.
        
        Args:
            force: Force refresh even if cached
            
        Returns:
            Updated DatabaseSchema
        """
        
    def _infer_type(self, values: List[Any]) -> str:
        """Infer type from list of values."""
        
    def _detect_nested_structure(self, field_values: List[Any]) -> Optional[Dict]:
        """Detect nested document/array structure."""
```

**Data Structures:**
```python
class DatabaseSchema:
    """Complete database schema."""
    database_name: str
    collections: List[CollectionSchema]
    last_updated: datetime
    analysis_time_ms: float

class CollectionSchema:
    """Schema for a single collection."""
    name: str
    document_count: int
    indexes: List[Index]
    fields: Dict[str, FieldInfo]
    sample_documents: List[Dict]
    sample_size: int
    average_doc_size_bytes: int

class FieldInfo:
    """Information about a database field."""
    name: str
    type: str                  # string, number, date, boolean, array, object
    is_required: bool          # Present in all documents
    is_array: bool             # Can be array
    nested_type: Optional[str] # Type of nested elements
    value_constraints: Dict    # min, max, enum, pattern, etc.
    examples: List[Any]        # Example values
    frequency: float           # % of documents with field

class Index:
    """Index information."""
    name: str
    fields: List[Tuple[str, int]]  # (field_name, direction)
    is_unique: bool
    is_sparse: bool
```

---

#### 1.2.2 Semantic Field Matcher (`src/schema_analyzer/semantic_matcher.py`)

**Purpose:** Match user field references to schema fields

**Class Definition:**
```python
class SemanticFieldMatcher:
    """
    Matches user-provided field names to actual schema fields.
    
    Matching strategies (in order):
    1. Exact match (100%)
    2. Case-insensitive (95%)
    3. Substring match (80%)
    4. Fuzzy match (Levenshtein) (variable)
    5. Semantic match (synonyms) (variable)
    """
    
    # Field synonyms and aliases
    FIELD_SYNONYMS = {
        "name": ["full_name", "person_name", "title"],
        "email": ["email_address", "mail"],
        "phone": ["phone_number", "telephone"],
        "created": ["created_at", "created_date", "date_created"],
        "updated": ["updated_at", "modified", "last_modified"],
        # ... more mappings
    }
    
    def __init__(self, schema: DatabaseSchema):
        """Initialize with database schema."""
        
    def match_field(self, user_input: str, collection: CollectionSchema) -> FieldMatch:
        """
        Match user field input to schema field.
        
        Args:
            user_input: User-provided field name
            collection: CollectionSchema to match against
            
        Returns:
            FieldMatch with matched field and confidence
        """
        
    def _exact_match(self, user_input: str, fields: List[str]) -> Optional[Tuple[str, float]]:
        """Exact match (100% confidence)."""
        
    def _case_insensitive_match(self, user_input: str, fields: List[str]) -> Optional[Tuple[str, float]]:
        """Case-insensitive match (95% confidence)."""
        
    def _substring_match(self, user_input: str, fields: List[str]) -> List[Tuple[str, float]]:
        """Substring match (80% confidence)."""
        
    def _fuzzy_match(self, user_input: str, fields: List[str]) -> List[Tuple[str, float]]:
        """Fuzzy match using Levenshtein distance."""
        
    def _semantic_match(self, user_input: str, fields: List[str]) -> List[Tuple[str, float]]:
        """Semantic match using synonyms."""
        
    def _calculate_levenshtein_distance(self, s1: str, s2: str) -> int:
        """Calculate Levenshtein distance between strings."""
        
    def _rank_candidates(self, candidates: List[Tuple[str, float]]) -> List[Tuple[str, float]]:
        """Rank candidates by confidence."""
```

**Data Structures:**
```python
class FieldMatch:
    """Field matching result."""
    user_input: str             # Original user input
    matched_field: str          # Matched field name
    confidence_score: float     # Match confidence (0-1)
    match_type: str             # exact, fuzzy, semantic, etc.
    alternative_matches: List[Tuple[str, float]]  # Other candidates
    explanation: str            # Why this match
```

**Algorithm for Matching:**
```
1. Normalize user input (lowercase, trim)
2. Try exact match (confidence = 1.0)
3. If no exact, try case-insensitive
4. If no match, try substring
5. If no match, try fuzzy (Levenshtein)
6. If no match, try semantic (synonyms)
7. Rank all candidates
8. Return top match with alternatives
```

---

### 1.3 Query Generation Module

#### 1.3.1 MongoDB Query Generator (`src/query_generator/mongo_generator.py`)

**Purpose:** Generate MongoDB queries from parsed intent and entities

**Class Definition:**
```python
class MongoDBQueryGenerator:
    """
    Generates MongoDB queries from parsed queries and entities.
    
    Supports:
    - Simple find queries
    - Filtered queries
    - Projected queries
    - Sorted queries
    - Aggregation pipelines
    """
    
    def __init__(self, schema: DatabaseSchema):
        """Initialize with database schema."""
        
    def generate(self, intent: IntentClassification, 
                entities: List[Entity], 
                collection: str) -> MongoQuery:
        """
        Generate MongoDB query from parsed intent and entities.
        
        Args:
            intent: IntentClassification from classifier
            entities: List of entities from extractor
            collection: Target collection name
            
        Returns:
            MongoQuery object
        """
        
    def _generate_find_query(self, entities: List[Entity]) -> MongoQuery:
        """Generate find() query."""
        
    def _generate_aggregation_pipeline(self, intent: str, 
                                      entities: List[Entity]) -> MongoQuery:
        """Generate aggregation pipeline."""
        
    def _build_filter(self, entities: List[Entity]) -> Dict:
        """
        Build MongoDB filter document.
        
        Supports operators:
        - $eq: Equality
        - $ne: Not equal
        - $gt, $gte: Greater than
        - $lt, $lte: Less than
        - $in, $nin: In/not in array
        - $regex: Pattern match
        - $exists: Field exists
        - $type: Type check
        """
        
    def _build_projection(self, entities: List[Entity]) -> Dict:
        """Build field projection (1 for include, 0 for exclude)."""
        
    def _build_sort(self, entities: List[Entity]) -> List[Tuple[str, int]]:
        """Build sort specification. 1=ascending, -1=descending."""
        
    def _handle_operators(self, operator: str, value: Any) -> Dict:
        """
        Convert operator to MongoDB operator.
        
        Mappings:
        - > → $gt
        - < → $lt
        - >= → $gte
        - <= → $lte
        - = → $eq
        - != → $ne
        - in → $in
        - contains → $regex
        """
        
    def _build_aggregation_stage(self, stage_type: str, 
                                entities: List[Entity]) -> Dict:
        """Build specific aggregation stage."""
```

**Data Structures:**
```python
class MongoQuery:
    """Represents a MongoDB query."""
    query_type: str             # find, aggregate
    collection_name: str
    filter: Dict                # Query filter
    projection: Dict            # Field selection
    sort: List[Tuple[str, int]]
    limit: int
    skip: int
    aggregation_pipeline: Optional[List[Dict]]
    explanation: str
    optimization_notes: List[str]
    
    def to_pymongo(self) -> Dict:
        """Convert to PyMongo query format."""
        
    def to_mongo_shell(self) -> str:
        """Convert to MongoDB shell syntax."""

class FilterCondition:
    """Single filter condition."""
    field: str
    operator: str               # $eq, $gt, etc.
    value: Any
    is_compound: bool           # For AND/OR
    sub_conditions: Optional[List['FilterCondition']]
```

**Algorithm for Find Queries:**
```
1. Extract filter entities (WHERE clauses)
2. Build filter document using operators
3. Extract projection entities (SELECT fields)
4. Build projection document
5. Extract sort entities
6. Build sort specification
7. Extract limit/skip entities
8. Set limit and skip
9. Return MongoQuery
```

**Algorithm for Aggregation:**
```
1. Determine aggregation intent (COUNT, SUM, AVG, GROUP, etc.)
2. Build $match stage from filters
3. Build $group stage if grouping
4. Build $project stage for field selection
5. Build $sort stage if sorting
6. Build $limit stage
7. Chain all stages
8. Return MongoQuery with pipeline
```

---

#### 1.3.2 Query Optimizer (`src/query_generator/query_optimizer.py`)

**Purpose:** Optimize generated queries for performance

**Class Definition:**
```python
class QueryOptimizer:
    """
    Optimizes MongoDB queries for better performance.
    
    Optimization strategies:
    1. Reorder filter conditions (selectivity first)
    2. Suggest indexes
    3. Remove redundant conditions
    4. Optimize projections
    5. Reorder aggregation stages
    """
    
    def __init__(self, schema: DatabaseSchema):
        """Initialize with schema for index information."""
        
    def optimize(self, query: MongoQuery) -> MongoQuery:
        """
        Optimize query and return optimized version.
        
        Returns:
            MongoQuery with optimizations applied
        """
        
    def _reorder_filters(self, filter_doc: Dict) -> Dict:
        """
        Reorder filter conditions by selectivity.
        
        Strategy: Most selective conditions first
        - Equality filters on indexed fields (highest priority)
        - Range filters on indexed fields
        - Regex/text filters
        - Non-indexed filters
        """
        
    def _suggest_indexes(self, query: MongoQuery) -> List[str]:
        """
        Suggest indexes that would improve query.
        
        Returns:
            List of suggested index specifications
        """
        
    def _estimate_cardinality(self, field: str, value: Any) -> float:
        """
        Estimate what % of documents match condition.
        
        0.0 = no documents match
        1.0 = all documents match
        """
        
    def _remove_redundancy(self, filter_doc: Dict) -> Dict:
        """
        Remove redundant or conflicting conditions.
        
        Examples:
        - {status: "active", status: "inactive"} → impossible
        - {age: {$gt: 10}, age: {$gt: 5}} → keep {$gt: 10}
        """
        
    def _optimize_projection(self, projection: Dict) -> Dict:
        """
        Optimize field projection.
        
        Strategies:
        - Exclude unnecessary fields
        - Include only required fields
        - Use projection to reduce network traffic
        """
```

---

### 1.4 Validation Module

#### 1.4.1 Query Validators (`src/utils/validators.py`)

**Purpose:** Validate queries before execution

**Class Definition:**
```python
class QueryValidator:
    """
    Validates MongoDB queries against multiple criteria.
    
    Validation categories:
    1. Syntax: Valid MongoDB operators
    2. Security: No injection, no modifications
    3. Schema: Fields exist, types match
    4. Performance: Est. time < limit, result size < limit
    """
    
    def __init__(self, schema: DatabaseSchema, config: Config):
        """Initialize validator."""
        
    def validate(self, query: MongoQuery) -> ValidationResult:
        """
        Validate query across all categories.
        
        Returns:
            ValidationResult with errors and warnings
        """
        
    def _validate_syntax(self, query: MongoQuery) -> List[ValidationError]:
        """Validate MongoDB operator syntax."""
        
    def _validate_security(self, query: MongoQuery) -> List[ValidationError]:
        """
        Validate security constraints.
        
        Checks:
        - No write operations (insert, update, delete)
        - No drop/truncate operations
        - No administrative commands
        - No code injection patterns
        """
        
    def _validate_schema_compatibility(self, query: MongoQuery) -> List[ValidationError]:
        """
        Validate against schema.
        
        Checks:
        - Collection exists
        - Fields exist in collection
        - Field types match filter values
        - Array operations on array fields
        """
        
    def _validate_performance(self, query: MongoQuery) -> List[ValidationError]:
        """
        Validate performance constraints.
        
        Checks:
        - Estimated execution time < timeout
        - Estimated result size < limit
        - Query is indexed or has indexes available
        """
        
    def _check_injection_patterns(self, value: Any) -> bool:
        """
        Check for injection attack patterns.
        
        Patterns:
        - MongoDB operators in string values ($where, etc.)
        - JavaScript code patterns
        - Unexpected data types
        """
```

**Data Structures:**
```python
class ValidationResult:
    """Result of query validation."""
    is_valid: bool
    errors: List[ValidationError]      # Must-fix issues
    warnings: List[ValidationWarning]  # Should-fix issues
    suggestions: List[str]             # Improvement suggestions

class ValidationError:
    """Validation error."""
    code: str                   # ERROR_CODE
    message: str                # Human-readable message
    location: str               # Where in query
    severity: str               # critical, error, warning
    suggestion: Optional[str]   # How to fix
```

---

### 1.5 Database Execution Module

#### 1.5.1 MongoDB Client (`src/database/mongo_client.py`)

**Purpose:** Safe MongoDB query execution

**Class Definition:**
```python
class MongoDBClient:
    """
    Manages MongoDB connection and safe query execution.
    
    Safety features:
    - Read-only enforcement
    - Timeout limits
    - Result limiting
    - Connection pooling
    """
    
    def __init__(self, connection_string: str, config: Config):
        """Initialize MongoDB client."""
        self.client = MongoClient(connection_string)
        self.db = self.client.get_database()
        self.timeout_seconds = config.query_timeout
        self.result_limit = config.result_limit
        
    def execute(self, query: MongoQuery, timeout: Optional[int] = None) -> ExecutionResult:
        """
        Execute validated query.
        
        Args:
            query: MongoQuery to execute
            timeout: Override default timeout
            
        Returns:
            ExecutionResult with data and metadata
            
        Raises:
            ExecutionError: If execution fails
        """
        
    def _execute_find(self, query: MongoQuery, timeout: int) -> List[Dict]:
        """Execute find query."""
        
    def _execute_aggregation(self, query: MongoQuery, timeout: int) -> List[Dict]:
        """Execute aggregation pipeline."""
        
    def _apply_timeout(self, cursor, timeout: int):
        """Apply timeout to cursor."""
        
    def _enforce_result_limit(self, results: List[Dict]) -> List[Dict]:
        """Enforce result size limit."""
        
    def get_connection_status(self) -> ConnectionStatus:
        """Get current connection status."""
        
    def close(self):
        """Close database connection."""
```

**Data Structures:**
```python
class ExecutionResult:
    """Result of query execution."""
    success: bool
    data: List[Dict]            # Query results
    document_count: int         # Number of documents returned
    total_documents: int        # Total matching documents
    execution_time_ms: float
    query_used: str             # Actual MongoDB query
    warnings: List[str]
    errors: Optional[List[str]]
    metadata: Dict

class ConnectionStatus:
    """Database connection status."""
    connected: bool
    database: str
    collections_available: int
    last_checked: datetime
    error_message: Optional[str]
```

---

### 1.6 API Module

#### 1.6.1 API Models (`src/api/models.py`)

**Pydantic Models:**
```python
class QueryRequest(BaseModel):
    """Request model for /api/query endpoint."""
    query: str                          # Natural language query
    collection: Optional[str] = None    # Specific collection
    explain: bool = False               # Include explanation
    timeout: int = 30                   # Timeout in seconds
    limit: int = 100                    # Result limit
    skip: int = 0                       # Skip N documents

class QueryResponse(BaseModel):
    """Response model for /api/query endpoint."""
    success: bool
    data: List[Dict]
    metadata: QueryMetadata
    explanation: Optional[QueryExplanation] = None

class QueryMetadata(BaseModel):
    """Query execution metadata."""
    execution_time_ms: float
    documents_returned: int
    total_documents: int
    timestamp: datetime
    mongodb_query: Dict

class QueryExplanation(BaseModel):
    """Query explanation."""
    natural_language_query: str
    intent: str
    confidence: float
    mongodb_equivalent: str
    entities_extracted: List[Dict]
    operations: List[str]

class ErrorResponse(BaseModel):
    """Standard error response."""
    success: bool = False
    error: str
    error_code: str
    details: Optional[Dict] = None
    suggestion: Optional[str] = None
```

#### 1.6.2 API Routes (`src/api/routes.py`)

**Endpoint Implementations:**
```python
@router.post("/api/query")
async def submit_query(request: QueryRequest) -> QueryResponse:
    """
    Submit natural language query.
    
    Flow:
    1. Validate request
    2. Parse query with NLP
    3. Get schema
    4. Generate MongoDB query
    5. Validate generated query
    6. Execute query
    7. Format results
    8. Return response
    """
    
@router.get("/api/schema")
async def get_schema(refresh: bool = False) -> SchemaResponse:
    """Get database schema."""
    
@router.get("/api/schema/{collection}")
async def get_collection_schema(collection: str) -> CollectionSchemaResponse:
    """Get collection schema."""
    
@router.post("/api/explain")
async def explain_query(request: ExplainRequest) -> ExplainResponse:
    """Explain how query would be interpreted."""
    
@router.get("/api/health")
async def health_check() -> HealthResponse:
    """Health check endpoint."""
```

---

## 2. Pseudo-code for Complex Algorithms

### 2.1 Query Parsing Algorithm

```
function parseQuery(query: string) → ParsedQuery:
    # Normalization
    normalized = query.toLowerCase().trim()
    
    # Sentence tokenization
    sentences = tokenizer.tokenize(normalized)
    
    tokens = []
    entities = []
    
    for sentence in sentences:
        # Word tokenization
        words = word_tokenizer.tokenize(sentence)
        
        for word in words:
            # POS tagging
            pos = pos_tagger.tag(word)
            
            # Lemmatization
            lemma = lemmatizer.lemmatize(word, pos)
            
            # Create token
            token = Token(
                text=word,
                pos_tag=pos,
                lemma=lemma,
                confidence=1.0
            )
            tokens.append(token)
        
        # Entity extraction
        sentence_entities = extractEntities(tokens)
        entities.extend(sentence_entities)
    
    # Calculate overall confidence
    confidence = calculateConfidence(entities)
    
    return ParsedQuery(
        original_query=query,
        tokens=tokens,
        entities=entities,
        confidence=confidence
    )
```

### 2.2 Field Matching Algorithm

```
function matchField(userInput: string, fields: List<string>) → FieldMatch:
    candidates = []
    
    # Try exact match
    for field in fields:
        if field == userInput:
            return FieldMatch(userInput, field, 1.0, "exact")
    
    # Try case-insensitive
    userLower = userInput.toLowerCase()
    for field in fields:
        if field.toLowerCase() == userLower:
            return FieldMatch(userInput, field, 0.95, "case_insensitive")
    
    # Try substring
    for field in fields:
        if userLower in field.toLowerCase():
            candidates.append((field, 0.80))
    
    # Try fuzzy matching (Levenshtein)
    for field in fields:
        distance = levenshtein(userLower, field.toLowerCase())
        similarity = 1.0 - (distance / max(len(userLower), len(field)))
        if similarity > 0.75:
            candidates.append((field, similarity * 0.85))
    
    # Try semantic matching (synonyms)
    for field in fields:
        if hasSynonym(userInput, field):
            candidates.append((field, 0.70))
    
    # Sort by confidence and return best
    candidates.sort(by=confidence, descending=True)
    
    if candidates.isEmpty():
        raise FieldNotFoundException(userInput)
    
    return FieldMatch(
        userInput=userInput,
        matchedField=candidates[0].field,
        confidence=candidates[0].confidence,
        alternatives=candidates[1:]
    )
```

### 2.3 Query Generation Algorithm

```
function generateQuery(intent: string, entities: List<Entity>, collection: string) → MongoQuery:
    filter = {}
    projection = {}
    sort = []
    limit = 100
    skip = 0
    
    for entity in entities:
        switch entity.type:
            case FIELD:
                # Build filter condition
                field = entity.value.field
                operator = entity.value.operator
                value = entity.value.value
                
                filterCondition = {
                    field: buildMongoOperator(operator, value)
                }
                filter.merge(filterCondition)
            
            case PROJECTION:
                # Add to projection
                projection[entity.value] = 1
            
            case SORT:
                # Add to sort
                field = entity.value.field
                direction = entity.value.direction  # asc or desc
                sort.append((field, 1 if direction == "asc" else -1))
            
            case LIMIT:
                limit = entity.value
            
            case SKIP:
                skip = entity.value
    
    # Determine query type based on intent
    if intent in ["FIND", "FILTER"]:
        return MongoQuery(
            queryType="find",
            collection=collection,
            filter=filter,
            projection=projection,
            sort=sort,
            limit=limit,
            skip=skip
        )
    
    else if intent in ["COUNT", "AGGREGATE"]:
        pipeline = buildAggregationPipeline(intent, filter, entities)
        return MongoQuery(
            queryType="aggregate",
            collection=collection,
            aggregationPipeline=pipeline
        )
```

### 2.4 Security Validation Algorithm

```
function validateSecurity(query: MongoQuery) → List<ValidationError>:
    errors = []
    
    # Check for write operations
    if query.queryType == "updateOne" or "insertOne" or "deleteOne":
        errors.append(ValidationError(
            code="WRITE_OPERATION_NOT_ALLOWED",
            message="Write operations are not permitted",
            severity="critical"
        ))
    
    # Check filter for injection patterns
    for field, condition in query.filter.items():
        if containsMongoOperator(condition):
            # Check if it's legitimate
            if not isLegitimateOperator(condition):
                errors.append(ValidationError(
                    code="INJECTION_ATTACK_DETECTED",
                    message="Potential injection detected",
                    severity="critical"
                ))
    
    # Check projection for injection
    for field in query.projection.keys():
        if field.contains("$") or field.contains(";"):
            errors.append(ValidationError(
                code="INVALID_FIELD",
                message=f"Invalid field name: {field}",
                severity="error"
            ))
    
    # Check for admin commands
    if containsAdminCommand(query):
        errors.append(ValidationError(
            code="ADMIN_COMMAND_DETECTED",
            message="Administrative commands not permitted",
            severity="critical"
        ))
    
    return errors
```

---

## 3. Error Handling Strategy

### 3.1 Exception Hierarchy

```python
class NLPException(Exception):
    """Base exception for NLP errors."""
    
class ParsingError(NLPException):
    """Query parsing failed."""
    
class ClassificationError(NLPException):
    """Intent classification failed."""
    
class ExtractionError(NLPException):
    """Entity extraction failed."""

class SchemaException(Exception):
    """Schema analysis errors."""
    
class SchemaAnalysisError(SchemaException):
    """Schema analysis failed."""
    
class FieldMatchingError(SchemaException):
    """Field matching failed."""

class QueryException(Exception):
    """Query generation errors."""
    
class GenerationError(QueryException):
    """Query generation failed."""
    
class ValidationError(QueryException):
    """Query validation failed."""

class ExecutionException(Exception):
    """Query execution errors."""
    
class ConnectionError(ExecutionException):
    """Database connection failed."""
    
class TimeoutError(ExecutionException):
    """Query execution timed out."""
    
class QueryExecutionError(ExecutionException):
    """MongoDB query failed."""
```

### 3.2 Error Handling Patterns

```python
# Pattern 1: Try-except with recovery
try:
    result = parser.parse(query)
except ParsingError as e:
    logger.error("Parsing failed: %s", e)
    # Fallback to LLM parsing
    result = llm_parser.parse(query)

# Pattern 2: Validation before processing
validation = validator.validate(query)
if not validation.is_valid:
    raise ValidationError(validation.errors)

# Pattern 3: Timeout handling
try:
    result = await asyncio.wait_for(
        execute_query(query),
        timeout=timeout_seconds
    )
except asyncio.TimeoutError:
    raise TimeoutError("Query execution timed out")

# Pattern 4: Resource cleanup
try:
    client = MongoClient(connection_string)
    result = client.execute(query)
finally:
    client.close()
```

---

## 4. Performance Optimization Techniques

### 4.1 Caching Strategy

```python
class CacheManager:
    """
    Three-level caching strategy.
    
    Level 1: Schema cache (1 hour TTL)
    Level 2: Field matching cache (24 hour TTL)
    Level 3: Query pattern cache (24 hour TTL)
    """
    
    def get(self, key: str) → Optional[Any]:
        """Get from cache with TTL check."""
        
    def set(self, key: str, value: Any, ttl_seconds: int = 3600):
        """Set in cache with TTL."""
        
    def invalidate(self, pattern: str):
        """Invalidate matching entries."""
```

### 4.2 Connection Pooling

```python
class ConnectionPool:
    """
    Manage database connection pool.
    
    Configuration:
    - maxPoolSize: 10
    - minPoolSize: 2
    - maxIdleTimeMS: 45000
    - serverSelectionTimeoutMS: 5000
    """
    
    def __init__(self, connection_string: str):
        self.client = MongoClient(
            connection_string,
            maxPoolSize=10,
            minPoolSize=2,
            serverSelectionTimeoutMS=5000
        )
```

### 4.3 Indexing Recommendations

**Recommended indexes for optimal performance:**

```python
# Users collection
db.users.createIndex({"status": 1})
db.users.createIndex({"created_at": -1})
db.users.createIndex({"status": 1, "created_at": -1})

# Orders collection
db.orders.createIndex({"customer_id": 1})
db.orders.createIndex({"order_date": -1})
db.orders.createIndex({"status": 1})

# Products collection
db.products.createIndex({"price": 1})
db.products.createIndex({"category": 1})
```

---

## 5. Testing Specifications

### 5.1 Unit Test Template

```python
class TestQueryParser:
    """Tests for QueryParser component."""
    
    @pytest.fixture
    def parser(self):
        return QueryParser()
    
    def test_simple_query_parsing(self, parser):
        """Test parsing of simple query."""
        result = parser.parse("Show all users")
        assert result.confidence > 0.9
        assert len(result.tokens) > 0
    
    def test_complex_query_parsing(self, parser):
        """Test parsing of complex query with multiple conditions."""
        result = parser.parse(
            "Find users with status active created after 2024-01-01"
        )
        assert result.confidence > 0.85
        assert len(result.entities) >= 3
    
    @pytest.mark.parametrize("query,expected_tokens", [
        ("show users", 2),
        ("show all users with status", 5),
        ("Find users, active users", 5),
    ])
    def test_tokenization(self, parser, query, expected_tokens):
        """Test tokenization with various inputs."""
        result = parser.parse(query)
        assert len(result.tokens) == expected_tokens
```

---

## 6. Deployment Configuration

### 6.1 Environment Variables

```bash
# Database
MONGODB_URL=mongodb+srv://user:pass@cluster.mongodb.net/dbname
MONGODB_TIMEOUT=30

# API
API_HOST=0.0.0.0
API_PORT=8000
API_LOG_LEVEL=info

# LLM
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4

# Performance
QUERY_TIMEOUT=30
RESULT_LIMIT=10000
CACHE_TTL=3600

# Security
API_KEY_SECRET=your-secret-key
JWT_SECRET=your-jwt-secret
ENABLE_RATE_LIMITING=true
RATE_LIMIT_PER_MINUTE=100
```

### 6.2 Configuration Management

```python
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    """Application configuration."""
    
    # Database
    mongodb_url: str
    mongodb_timeout: int = 30
    
    # API
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_log_level: str = "info"
    
    # Performance
    query_timeout: int = 30
    result_limit: int = 10000
    cache_ttl: int = 3600
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

settings = Settings()
```

---

This Technical Specifications document provides detailed implementation guidance for all system components, including algorithms, data structures, and code patterns.
