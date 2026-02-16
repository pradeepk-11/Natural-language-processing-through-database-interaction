# API Documentation
## NLP Through Database Interaction

---

## 1. API Overview

### 1.1 Base Information
- **Base URL:** `http://localhost:8000/api` (development) or `https://api.example.com/api` (production)
- **API Version:** v1
- **Response Format:** JSON
- **Authentication:** API Key or JWT Token (optional for development, required for production)
- **Rate Limit:** 100 requests per minute per API key

### 1.2 Response Structure

All API responses follow a consistent structure:

#### Success Response (2xx)
```json
{
    "success": true,
    "data": {},
    "metadata": {
        "timestamp": "2024-02-16T10:30:00Z",
        "execution_time_ms": 150
    }
}
```

#### Error Response (4xx, 5xx)
```json
{
    "success": false,
    "error": "Error message",
    "error_code": "ERROR_CODE",
    "details": {},
    "suggestion": "Recommended action or fix"
}
```

### 1.3 HTTP Status Codes

| Code | Meaning | Use Case |
|------|---------|----------|
| 200 | OK | Successful query execution |
| 400 | Bad Request | Invalid query syntax or parameters |
| 401 | Unauthorized | Missing or invalid API key |
| 403 | Forbidden | Insufficient permissions |
| 404 | Not Found | Collection or resource not found |
| 409 | Conflict | Query conflicts with database state |
| 422 | Unprocessable Entity | Validation failed |
| 429 | Too Many Requests | Rate limit exceeded |
| 500 | Internal Server Error | System error |
| 503 | Service Unavailable | Service temporarily unavailable |

---

## 2. Authentication

### 2.1 API Key Authentication
**Header:** `X-API-Key`

```bash
curl -H "X-API-Key: your_api_key_here" \
     http://localhost:8000/api/query
```

### 2.2 JWT Token Authentication
**Header:** `Authorization: Bearer <token>`

```bash
curl -H "Authorization: Bearer eyJhbGc..." \
     http://localhost:8000/api/query
```

### 2.3 Getting an API Key

**Endpoint:** `POST /api/auth/create-key`

**Request:**
```json
{
    "name": "My Application",
    "expires_in_days": 30
}
```

**Response:**
```json
{
    "success": true,
    "data": {
        "api_key": "sk_live_1234567890abcdef",
        "created_at": "2024-02-16T10:30:00Z",
        "expires_at": "2024-03-17T10:30:00Z"
    }
}
```

---

## 3. Core API Endpoints

### 3.1 Submit Natural Language Query

**Endpoint:** `POST /api/query`

**Description:** Convert natural language query to MongoDB operation and execute

**Request Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| query | string | Yes | Natural language query |
| collection | string | No | Specific collection to query (auto-detect if omitted) |
| explain | boolean | No | Include query explanation (default: false) |
| timeout | integer | No | Query timeout in seconds (default: 30, max: 300) |
| limit | integer | No | Maximum documents to return (default: 100, max: 10000) |
| skip | integer | No | Number of documents to skip (default: 0) |

**Request Examples:**

```bash
# Simple request
curl -X POST http://localhost:8000/api/query \
     -H "Content-Type: application/json" \
     -d '{
       "query": "Show me all active users"
     }'

# Request with options
curl -X POST http://localhost:8000/api/query \
     -H "Content-Type: application/json" \
     -d '{
       "query": "Find users created in the last 7 days",
       "collection": "users",
       "explain": true,
       "timeout": 60,
       "limit": 50,
       "skip": 0
     }'
```

**Success Response (200):**
```json
{
    "success": true,
    "data": [
        {
            "_id": "507f1f77bcf86cd799439011",
            "name": "John Doe",
            "email": "john@example.com",
            "status": "active",
            "created_at": "2024-02-10T10:30:00Z"
        },
        {
            "_id": "507f1f77bcf86cd799439012",
            "name": "Jane Smith",
            "email": "jane@example.com",
            "status": "active",
            "created_at": "2024-02-12T14:20:00Z"
        }
    ],
    "metadata": {
        "execution_time_ms": 45,
        "documents_returned": 2,
        "total_matching_documents": 2,
        "timestamp": "2024-02-16T10:30:00Z",
        "mongodb_query": {
            "find": "users",
            "filter": {"status": "active"},
            "projection": {}
        }
    },
    "explanation": {
        "natural_language_query": "Show me all active users",
        "intent": "FIND",
        "confidence": 0.98,
        "mongodb_equivalent": "db.users.find({status: 'active'})",
        "entities_extracted": [
            {
                "type": "field",
                "text": "active",
                "matched_field": "status",
                "value": "active"
            }
        ]
    }
}
```

**Error Response (400):**
```json
{
    "success": false,
    "error": "Invalid query syntax",
    "error_code": "INVALID_QUERY",
    "details": {
        "parsing_error": "Could not understand 'xyz' in query",
        "suggestions": [
            "Try: 'Show me active users'",
            "Try: 'Find users with status active'"
        ]
    },
    "suggestion": "Check query syntax and try again"
}
```

**Error Response (404):**
```json
{
    "success": false,
    "error": "Collection not found",
    "error_code": "COLLECTION_NOT_FOUND",
    "details": {
        "requested_collection": "customers",
        "available_collections": ["users", "orders", "products"]
    },
    "suggestion": "Did you mean 'users'? Check available collections."
}
```

**Error Response (429):**
```json
{
    "success": false,
    "error": "Rate limit exceeded",
    "error_code": "RATE_LIMIT_EXCEEDED",
    "details": {
        "limit": "100 requests per minute",
        "reset_at": "2024-02-16T10:31:00Z",
        "requests_made": 101
    },
    "suggestion": "Wait for rate limit reset before making more requests"
}
```

---

### 3.2 Get Database Schema

**Endpoint:** `GET /api/schema`

**Description:** Retrieve the complete database schema

**Query Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| refresh | boolean | No | Force refresh schema (default: false) |
| include_samples | boolean | No | Include sample documents (default: true) |
| sample_size | integer | No | Number of sample docs per collection (default: 5) |

**Request Examples:**

```bash
# Get cached schema
curl http://localhost:8000/api/schema

# Force refresh
curl "http://localhost:8000/api/schema?refresh=true"

# Without samples
curl "http://localhost:8000/api/schema?include_samples=false"
```

**Success Response (200):**
```json
{
    "success": true,
    "data": {
        "database_name": "myapp",
        "collections": [
            {
                "name": "users",
                "document_count": 1250,
                "fields": {
                    "_id": {
                        "type": "ObjectId",
                        "required": true,
                        "is_array": false
                    },
                    "name": {
                        "type": "string",
                        "required": true,
                        "is_array": false,
                        "examples": ["John Doe", "Jane Smith"]
                    },
                    "email": {
                        "type": "string",
                        "required": true,
                        "is_array": false,
                        "unique": true
                    },
                    "status": {
                        "type": "string",
                        "required": true,
                        "is_array": false,
                        "enum": ["active", "inactive", "pending"],
                        "examples": ["active", "inactive"]
                    },
                    "created_at": {
                        "type": "date",
                        "required": true,
                        "is_array": false
                    },
                    "tags": {
                        "type": "array",
                        "required": false,
                        "is_array": true,
                        "element_type": "string",
                        "examples": [["vip", "customer"], ["free_tier"]]
                    },
                    "profile": {
                        "type": "object",
                        "required": false,
                        "is_array": false,
                        "nested_fields": {
                            "bio": {"type": "string"},
                            "avatar_url": {"type": "string"}
                        }
                    }
                },
                "indexes": [
                    {
                        "name": "_id_",
                        "fields": ["_id"],
                        "unique": true
                    },
                    {
                        "name": "email_1",
                        "fields": ["email"],
                        "unique": true
                    },
                    {
                        "name": "status_1_created_at_-1",
                        "fields": ["status", "created_at"],
                        "unique": false
                    }
                ],
                "sample_documents": [
                    {
                        "_id": "507f1f77bcf86cd799439011",
                        "name": "John Doe",
                        "email": "john@example.com",
                        "status": "active",
                        "created_at": "2024-02-10T10:30:00Z"
                    }
                ]
            }
        ],
        "last_updated": "2024-02-16T10:00:00Z"
    },
    "metadata": {
        "execution_time_ms": 120,
        "timestamp": "2024-02-16T10:30:00Z"
    }
}
```

**Error Response (500):**
```json
{
    "success": false,
    "error": "Database connection failed",
    "error_code": "DB_CONNECTION_ERROR",
    "details": {
        "message": "Could not connect to MongoDB"
    },
    "suggestion": "Check database connection settings"
}
```

---

### 3.3 Get Collection Schema

**Endpoint:** `GET /api/schema/{collection}`

**Description:** Retrieve schema for a specific collection

**Path Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| collection | string | Yes | Collection name |

**Query Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| include_samples | boolean | No | Include sample documents (default: true) |
| sample_size | integer | No | Number of sample docs (default: 5) |

**Request Examples:**

```bash
# Get users collection schema
curl http://localhost:8000/api/schema/users

# With samples
curl "http://localhost:8000/api/schema/users?include_samples=true&sample_size=10"
```

**Success Response (200):**
```json
{
    "success": true,
    "data": {
        "name": "users",
        "document_count": 1250,
        "fields": {
            "_id": {"type": "ObjectId", "required": true},
            "name": {"type": "string", "required": true},
            "email": {"type": "string", "required": true},
            "status": {
                "type": "string",
                "required": true,
                "enum": ["active", "inactive", "pending"]
            },
            "created_at": {"type": "date", "required": true}
        },
        "indexes": [
            {"name": "_id_", "fields": ["_id"], "unique": true},
            {"name": "email_1", "fields": ["email"], "unique": true}
        ],
        "sample_documents": [...]
    },
    "metadata": {
        "execution_time_ms": 45,
        "timestamp": "2024-02-16T10:30:00Z"
    }
}
```

---

### 3.4 Explain Query

**Endpoint:** `POST /api/explain`

**Description:** Get explanation of how query would be interpreted

**Request Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| query | string | Yes | Natural language query |
| collection | string | No | Specific collection (auto-detect if omitted) |

**Request Example:**

```bash
curl -X POST http://localhost:8000/api/explain \
     -H "Content-Type: application/json" \
     -d '{
       "query": "Find users with status active created after 2024-02-01",
       "collection": "users"
     }'
```

**Success Response (200):**
```json
{
    "success": true,
    "data": {
        "natural_language_query": "Find users with status active created after 2024-02-01",
        "intent": "FIND",
        "confidence": 0.96,
        "entities_extracted": [
            {
                "type": "field",
                "text": "users",
                "entity": "collection_name",
                "value": "users"
            },
            {
                "type": "filter",
                "text": "status active",
                "field": "status",
                "operator": "=",
                "value": "active"
            },
            {
                "type": "filter",
                "text": "created after 2024-02-01",
                "field": "created_at",
                "operator": ">",
                "value": "2024-02-01T00:00:00Z"
            }
        ],
        "mongodb_equivalent": "db.users.find({status: 'active', created_at: {$gt: ISODate('2024-02-01T00:00:00Z')}})",
        "query_structure": {
            "operation": "find",
            "collection": "users",
            "filter": {
                "status": {"$eq": "active"},
                "created_at": {"$gt": "2024-02-01T00:00:00Z"}
            },
            "projection": {},
            "sort": [],
            "limit": null,
            "skip": 0
        },
        "alternative_interpretations": [
            {
                "interpretation": "Users with 'active' status created in the past",
                "confidence": 0.85,
                "mongodb_query": "..."
            }
        ],
        "warnings": [],
        "optimizations": [
            "Suggested index: status, created_at"
        ]
    },
    "metadata": {
        "execution_time_ms": 120,
        "timestamp": "2024-02-16T10:30:00Z"
    }
}
```

---

### 3.5 Health Check

**Endpoint:** `GET /api/health`

**Description:** Check API and database health status

**Request Example:**

```bash
curl http://localhost:8000/api/health
```

**Success Response (200):**
```json
{
    "success": true,
    "data": {
        "status": "healthy",
        "api": {
            "status": "running",
            "version": "1.0.0"
        },
        "database": {
            "status": "connected",
            "database_name": "myapp",
            "collections_available": 5,
            "response_time_ms": 2
        },
        "cache": {
            "status": "operational",
            "cached_items": 12,
            "memory_usage_mb": 2.3
        },
        "checks": {
            "api": "✓",
            "database": "✓",
            "cache": "✓"
        }
    },
    "metadata": {
        "timestamp": "2024-02-16T10:30:00Z"
    }
}
```

**Error Response (503):**
```json
{
    "success": false,
    "error": "Service unhealthy",
    "error_code": "SERVICE_UNHEALTHY",
    "details": {
        "status": "degraded",
        "api": {"status": "running"},
        "database": {
            "status": "disconnected",
            "error": "Connection timeout"
        },
        "cache": {"status": "operational"}
    }
}
```

---

### 3.6 Query History (Optional)

**Endpoint:** `GET /api/history`

**Description:** Get previously executed queries

**Query Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| limit | integer | No | Number of queries to return (default: 10, max: 100) |
| offset | integer | No | Offset for pagination (default: 0) |
| collection | string | No | Filter by collection |
| status | string | No | Filter by status (success, error, timeout) |

**Request Example:**

```bash
curl "http://localhost:8000/api/history?limit=20&collection=users"
```

**Success Response (200):**
```json
{
    "success": true,
    "data": [
        {
            "id": "query_1234567890",
            "query": "Show me active users",
            "collection": "users",
            "intent": "FIND",
            "status": "success",
            "executed_at": "2024-02-16T10:25:00Z",
            "execution_time_ms": 45,
            "documents_returned": 25,
            "mongodb_query": "{\"find\": \"users\", \"filter\": {\"status\": \"active\"}}"
        },
        {
            "id": "query_1234567891",
            "query": "Count total orders",
            "collection": "orders",
            "intent": "COUNT",
            "status": "success",
            "executed_at": "2024-02-16T10:20:00Z",
            "execution_time_ms": 25,
            "documents_returned": 1
        }
    ],
    "pagination": {
        "limit": 10,
        "offset": 0,
        "total": 42,
        "has_more": true
    },
    "metadata": {
        "timestamp": "2024-02-16T10:30:00Z"
    }
}
```

---

## 4. Supported Query Patterns

### 4.1 Find/Search Queries

| Pattern | Example | MongoDB Equivalent |
|---------|---------|-------------------|
| Basic find | "Show all users" | `db.users.find({})` |
| Equality | "Find users with status active" | `db.users.find({status: 'active'})` |
| Range | "Users created after 2024-01-01" | `db.users.find({created_at: {$gte: ISODate(...)}})` |
| Multiple conditions | "Active users from NYC" | `db.users.find({status: 'active', city: 'NYC'})` |
| Negation | "Users who are not inactive" | `db.users.find({status: {$ne: 'inactive'}})` |
| Pattern matching | "Users with email containing 'gmail'" | `db.users.find({email: {$regex: 'gmail'}})` |

### 4.2 Aggregation Queries

| Pattern | Example | Intent |
|---------|---------|--------|
| Count | "How many active users?" | COUNT |
| Distinct | "What statuses do we have?" | DISTINCT |
| Sum | "Total orders amount" | AGGREGATE |
| Average | "Average order value" | AGGREGATE |
| Group | "Users grouped by status" | AGGREGATE |

### 4.3 Sort & Limit Queries

| Pattern | Example | Effect |
|---------|---------|--------|
| Sort ascending | "Users sorted by name" | `sort: [['name', 1]]` |
| Sort descending | "Latest orders first" | `sort: [['created_at', -1]]` |
| Limit | "Top 10 users" | `limit: 10` |
| Combination | "Top 5 users by score" | `sort: [['score', -1]], limit: 5` |

---

## 5. Error Codes Reference

### 5.1 Client Errors (4xx)

| Code | Description | HTTP Status |
|------|-------------|-------------|
| INVALID_QUERY | Query syntax is invalid | 400 |
| INVALID_COLLECTION | Collection does not exist | 404 |
| PARSING_ERROR | NLP parsing failed | 400 |
| ENTITY_EXTRACTION_ERROR | Could not extract entities | 400 |
| INTENT_CLASSIFICATION_ERROR | Could not determine query intent | 400 |
| FIELD_NOT_FOUND | Field does not exist in schema | 400 |
| TYPE_MISMATCH | Field value type doesn't match | 400 |
| UNAUTHORIZED | Missing or invalid API key | 401 |
| FORBIDDEN | Insufficient permissions | 403 |
| RATE_LIMIT_EXCEEDED | Too many requests | 429 |

### 5.2 Server Errors (5xx)

| Code | Description | HTTP Status |
|------|-------------|-------------|
| QUERY_TIMEOUT | Query execution timed out | 504 |
| DB_CONNECTION_ERROR | Database connection failed | 500 |
| DB_QUERY_ERROR | Database query execution failed | 500 |
| INTERNAL_ERROR | Unexpected internal error | 500 |
| SERVICE_UNAVAILABLE | Service temporarily unavailable | 503 |

---

## 6. Request/Response Examples

### 6.1 Example 1: Simple Filter Query

**Request:**
```bash
curl -X POST http://localhost:8000/api/query \
     -H "Content-Type: application/json" \
     -H "X-API-Key: your_api_key" \
     -d '{
       "query": "Find all products with price less than 100",
       "collection": "products"
     }'
```

**Response:**
```json
{
    "success": true,
    "data": [
        {
            "_id": "prod_001",
            "name": "Widget A",
            "price": 29.99,
            "stock": 150
        },
        {
            "_id": "prod_002",
            "name": "Widget B",
            "price": 49.99,
            "stock": 75
        }
    ],
    "metadata": {
        "execution_time_ms": 35,
        "documents_returned": 2,
        "total_matching_documents": 2,
        "timestamp": "2024-02-16T10:30:00Z"
    }
}
```

### 6.2 Example 2: Aggregation Query

**Request:**
```bash
curl -X POST http://localhost:8000/api/query \
     -H "Content-Type: application/json" \
     -d '{
       "query": "What is the average order value by customer?",
       "explain": true
     }'
```

**Response:**
```json
{
    "success": true,
    "data": [
        {
            "_id": "cust_001",
            "customer_name": "John Doe",
            "average_order_value": 125.50,
            "order_count": 4
        },
        {
            "_id": "cust_002",
            "customer_name": "Jane Smith",
            "average_order_value": 89.25,
            "order_count": 8
        }
    ],
    "metadata": {
        "execution_time_ms": 120,
        "documents_returned": 2,
        "timestamp": "2024-02-16T10:30:00Z"
    },
    "explanation": {
        "intent": "AGGREGATE",
        "mongodb_equivalent": "db.orders.aggregate([{$group: {_id: '$customer_id', avg_value: {$avg: '$total'}}}])",
        "operations": [
            "Group orders by customer",
            "Calculate average order value per customer"
        ]
    }
}
```

### 6.3 Example 3: Error Response

**Request:**
```bash
curl -X POST http://localhost:8000/api/query \
     -H "Content-Type: application/json" \
     -d '{
       "query": "Show xyz from invalid_table"
     }'
```

**Response:**
```json
{
    "success": false,
    "error": "Invalid query",
    "error_code": "INVALID_QUERY",
    "details": {
        "parsing_error": "Cannot parse field 'xyz' from query",
        "collection_issue": "Collection 'invalid_table' does not exist"
    },
    "suggestion": "Available collections: users, products, orders. Try: 'Show users from users table'"
}
```

---

## 7. Rate Limiting

### 7.1 Rate Limit Headers

All responses include rate limit information in headers:

```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 2024-02-16T10:31:00Z
```

### 7.2 Rate Limit Behavior

- **Limit:** 100 requests per minute per API key
- **Behavior:** Requests exceeding limit return 429 status
- **Reset:** Limits reset every 60 seconds

---

## 8. Pagination

### 8.1 Pagination Parameters

For endpoints returning large datasets:

```json
{
    "limit": 10,
    "offset": 0,
    "total": 250,
    "has_more": true,
    "page": 1,
    "pages": 25
}
```

### 8.2 Pagination Example

```bash
# Get first page
curl "http://localhost:8000/api/history?limit=10&offset=0"

# Get second page
curl "http://localhost:8000/api/history?limit=10&offset=10"

# Get all with 50 per page
curl "http://localhost:8000/api/history?limit=50&offset=0"
```

---

## 9. Query Best Practices

### 9.1 Do's
- ✓ Use natural, conversational language
- ✓ Be specific about fields and values
- ✓ Use standard date formats (YYYY-MM-DD)
- ✓ Specify collection when not obvious
- ✓ Include relevant filters and conditions

### 9.2 Don'ts
- ✗ Don't use SQL syntax
- ✗ Don't attempt to modify data
- ✗ Don't use very vague queries
- ✗ Don't request more than 10,000 documents
- ✗ Don't make requests in tight loops

---

## 10. SDK & Client Libraries

### 10.1 Python Example

```python
import requests

class NLPDatabaseClient:
    def __init__(self, api_key, base_url="http://localhost:8000/api"):
        self.api_key = api_key
        self.base_url = base_url
        self.headers = {"X-API-Key": api_key}
    
    def query(self, query, collection=None):
        payload = {"query": query}
        if collection:
            payload["collection"] = collection
        
        response = requests.post(
            f"{self.base_url}/query",
            json=payload,
            headers=self.headers
        )
        return response.json()
    
    def get_schema(self, collection=None):
        url = f"{self.base_url}/schema"
        if collection:
            url += f"/{collection}"
        
        response = requests.get(url, headers=self.headers)
        return response.json()

# Usage
client = NLPDatabaseClient("your_api_key")
result = client.query("Show me active users")
print(result)
```

### 10.2 JavaScript/Node.js Example

```javascript
class NLPDatabaseClient {
    constructor(apiKey, baseUrl = "http://localhost:8000/api") {
        this.apiKey = apiKey;
        this.baseUrl = baseUrl;
    }
    
    async query(query, collection = null) {
        const payload = { query };
        if (collection) payload.collection = collection;
        
        const response = await fetch(`${this.baseUrl}/query`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-API-Key': this.apiKey
            },
            body: JSON.stringify(payload)
        });
        
        return response.json();
    }
}

// Usage
const client = new NLPDatabaseClient('your_api_key');
const result = await client.query('Show me active users');
console.log(result);
```

---

## 11. Webhooks (Optional Future Feature)

Webhooks can be configured to receive notifications for long-running queries or errors.

**Webhook Events:**
- `query.completed`
- `query.failed`
- `query.timeout`
- `db.connection_lost`

---

## 12. API Versioning

Current version: **v1**

Future versions will maintain backward compatibility or provide deprecation warnings.

Version in URL: `http://localhost:8000/api/v1/query`
