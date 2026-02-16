"""Development setup and guidelines."""

# Development Setup Guide

## Prerequisites
- Python 3.9+
- MongoDB 4.4+ (or Docker for containerized MongoDB)
- Git
- Virtual environment manager (venv or conda)

## Setup Instructions

### 1. Clone the Repository
```bash
git clone <repository-url>
cd Natural-language-processing-through-database-interaction
```

### 2. Create Virtual Environment
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\\Scripts\\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment
```bash
cp .env.example .env
# Edit .env with your configuration
```

### 5. Start MongoDB (Docker)
```bash
docker-compose up mongo
```

### 6. Run the Application
```bash
python -m uvicorn src.main:app --reload
```

The API will be available at `http://localhost:8000`

## Development Workflow

### Running Tests
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html

# Run specific test
pytest tests/test_nlp/test_query_parser.py

# Run with verbose output
pytest -v
```

### Code Quality

```bash
# Format code
black src/ tests/

# Sort imports
isort src/ tests/

# Lint code
flake8 src/ tests/
pylint src/

# Type checking
mypy src/
```

### Pre-commit Hooks
```bash
# Install pre-commit
pip install pre-commit

# Install hooks
pre-commit install

# Run manually
pre-commit run --all-files
```

## Project Structure

```
.
├── src/
│   ├── api/              # FastAPI routes and models
│   ├── nlp/              # NLP processing modules
│   ├── schema_analyzer/  # Schema analysis
│   ├── query_generator/  # Query generation
│   ├── database/         # Database access
│   ├── utils/            # Utilities
│   ├── config.py         # Configuration
│   └── main.py           # Application entry point
├── tests/                # Test suites
├── config/               # Configuration files
├── docs/                 # Documentation
├── requirements.txt      # Dependencies
└── docker-compose.yml    # Docker setup
```

## Useful Commands

```bash
# Start development server with auto-reload
uvicorn src.main:app --reload

# Run tests with coverage
pytest --cov=src --cov-report=term-missing

# Format and lint code
black src/ && isort src/ && flake8 src/

# Start MongoDB and API together
docker-compose up

# Access MongoDB shell
docker-compose exec mongo mongosh

# View API documentation
# Open http://localhost:8000/docs
```

## Database Setup

### Initialize MongoDB

```javascript
// init-mongo.js
db.users.insertMany([
    {
        _id: ObjectId(),
        name: "John Doe",
        email: "john@example.com",
        status: "active",
        created_at: new Date("2024-02-10")
    },
    {
        _id: ObjectId(),
        name: "Jane Smith",
        email: "jane@example.com",
        status: "active",
        created_at: new Date("2024-02-12")
    }
]);

db.users.createIndex({ status: 1 });
db.users.createIndex({ created_at: -1 });
```

## Debugging

### Using PyCharm
1. Open project in PyCharm
2. Configure Python interpreter to use venv
3. Set up run configuration for `src/main.py`
4. Use breakpoints and debugger

### Using VSCode
1. Install Python extension
2. Select Python interpreter (venv)
3. Create `.vscode/launch.json` debug configuration
4. Use F5 to start debugging

### Using pdb
```python
import pdb; pdb.set_trace()  # Set breakpoint
```

## Common Issues

### Port Already in Use
```bash
# Kill process on port 8000
lsof -ti:8000 | xargs kill -9  # macOS/Linux
netstat -ano | findstr :8000   # Windows
```

### MongoDB Connection Failed
- Ensure MongoDB is running
- Check MONGODB_URL in .env
- Verify network connectivity

### Import Errors
```bash
# Ensure PYTHONPATH includes project root
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
```

## Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [MongoDB Documentation](https://docs.mongodb.com/)
- [pytest Documentation](https://docs.pytest.org/)
- [Python Best Practices](https://pep8.org/)
