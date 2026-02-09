# Glam Pro - AI Beauty Chatbot

A production-ready AI-powered beauty chatbot using **FastAPI + Django microservices architecture**.

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         CLIENT                                  │
│                    (Mobile/Web App)                             │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    FastAPI (AI Service)                         │
│                      Port 8000                                  │
├─────────────────────────────────────────────────────────────────┤
│  • Intent Classification (LLM)                                  │
│  • Beauty Advice Generation (LLM)                               │
│  • Concern Extraction (LLM)                                     │
│  • Sponsor Product Selection (Deterministic Rules)              │
│  • Config Caching (TTL: 5 min)                                  │
├─────────────────────────────────────────────────────────────────┤
│  NO database │ NO Django imports │ HTTP only                    │
└─────────────────────────────────────────────────────────────────┘
         │                                           │
         │ HTTP GET                                  │
         │ /api/config/concerns/                     │
         │ /api/config/products/                     │
         ▼                                           │
┌─────────────────────────────────────────────────────────────────┐
│                    Django (Backend)                             │
│                      Port 8001                                  │
├─────────────────────────────────────────────────────────────────┤
│  • Concerns Registry (CRUD + Admin)                             │
│  • Products Registry (CRUD + Admin)                             │
│  • Sponsors Management (Budget, Tiers)                          │
│  • Admin UI (Django Admin)                                      │
│  • Read-Only Config API                                         │
├─────────────────────────────────────────────────────────────────┤
│  MySQL 8.0 │ Django ORM │ Django Admin                          │
└─────────────────────────────────────────────────────────────────┘
         │
         │
         ▼
┌─────────────────────────────────────────────────────────────────┐
│                    MySQL 8.0 Database                           │
│                      Port 3306                                  │
├─────────────────────────────────────────────────────────────────┤
│  • Persistent storage for all business data                     │
│  • ONLY accessible by Django service                            │
│  • utf8mb4 charset for full Unicode support                     │
└─────────────────────────────────────────────────────────────────┘
         
┌─────────────────────────────────────────────────────────────────┐
│                    Ollama (LLM Service)                         │
│                      Port 11434                                 │
├─────────────────────────────────────────────────────────────────┤
│  • Mistral 7B Model                                             │
│  • Local inference                                              │
│  • No external API calls                                        │
└─────────────────────────────────────────────────────────────────┘
```

## 🚀 Quick Start

### Prerequisites

1. **Docker & Docker Compose** installed
2. **Ollama** running locally with Mistral model:
   ```bash
   # Install Ollama: https://ollama.ai/
   ollama pull mistral
   ollama serve  # Keep running on port 11434
   ```

### Start Services

```bash
cd glam-pro
docker-compose up --build
```

### Endpoints

| Service | URL | Description |
|---------|-----|-------------|
| Chat API | http://localhost:8000/api/chat | Main chat endpoint |
| API Docs | http://localhost:8000/docs | Swagger UI |
| Django Admin | http://localhost:8001/admin | Admin UI |
| Concerns API | http://localhost:8001/api/config/concerns/ | Concerns list |
| Products API | http://localhost:8001/api/config/products/ | Products list |
| Health (AI) | http://localhost:8000/api/health | AI service health |
| Health (Django) | http://localhost:8001/api/health/ | Django health |

### Admin Credentials

- **Username:** `admin`
- **Password:** `changeme`

## 📝 API Usage

### Chat Endpoint

```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "How do I fix dry and damaged hair?",
    "user_id": "user_123",
    "user_region": "US"
  }'
```

### Response Example

```json
{
  "response": "For dry and damaged hair, I recommend...",
  "intent": "BEAUTY_ADVICE",
  "sponsored_product": {
    "product_id": "product_001",
    "name": "Hydrating Hair Mask",
    "brand": "GlowLab",
    "description": "Intensive moisture treatment...",
    "price": "$24.99",
    "discount_code": "GLAM15",
    "image_url": "https://example.com/image.jpg",
    "disclosure": "Sponsored"
  }
}
```

## 🔧 Configuration

### Environment Variables

#### AI Service (FastAPI)

| Variable | Default | Description |
|----------|---------|-------------|
| `DJANGO_URL` | `http://backend:8001` | Django backend URL |
| `OLLAMA_URL` | `http://localhost:11434` | Ollama LLM URL |
| `CONFIG_CACHE_TTL` | `300` | Config cache TTL in seconds |
| `CORS_ORIGINS` | `*` | Allowed CORS origins |

#### Backend (Django)

| Variable | Default | Description |
|----------|---------|-------------|
| `DJANGO_SECRET_KEY` | (required) | Django secret key |
| `DJANGO_DEBUG` | `False` | Debug mode |
| `ALLOWED_HOSTS` | `*` | Allowed hosts |
| `DB_ENGINE` | `django.db.backends.mysql` | Database engine |
| `DB_NAME` | `glampro_db` | MySQL database name |
| `DB_USER` | `glampro_user` | MySQL username |
| `DB_PASSWORD` | (required) | MySQL password |
| `DB_HOST` | `mysql` | MySQL host |
| `DB_PORT` | `3306` | MySQL port |
| `DJANGO_SUPERUSER_USERNAME` | `admin` | Auto-create admin username |
| `DJANGO_SUPERUSER_PASSWORD` | `changeme` | Auto-create admin password |

#### MySQL Database

| Variable | Default | Description |
|----------|---------|-------------|
| `MYSQL_ROOT_PASSWORD` | (required) | MySQL root password |
| `MYSQL_DATABASE` | `glampro_db` | Database name |
| `MYSQL_USER` | `glampro_user` | Database user |
| `MYSQL_PASSWORD` | (required) | User password |

## 📁 Project Structure

```
glam-pro/
├── ai-service/           # FastAPI (AI/LLM only)
│   ├── app/
│   │   ├── api/          # API routes
│   │   ├── core/         # Intent classification
│   │   ├── handlers/     # Request handlers
│   │   ├── models/       # Pydantic models
│   │   ├── services/     # AI service
│   │   ├── sponsorship/  # Sponsor engine
│   │   ├── utils/        # Utilities
│   │   ├── config_client.py  # Django config fetcher
│   │   └── main.py       # FastAPI app
│   ├── Dockerfile
│   └── requirements.txt
│
├── backend/              # Django (Business logic)
│   ├── backend/          # Django project
│   ├── concerns/         # Concerns app
│   ├── products/         # Products app
│   ├── sponsors/         # Sponsors app
│   ├── fixtures/         # Initial data
│   ├── Dockerfile
│   └── requirements.txt
│
├── docker-compose.yml
└── README.md
```

## 🔄 How Config Sync Works

1. **Django owns the data**: Concerns, Products, and Sponsors are managed via Django Admin
2. **FastAPI fetches via HTTP**: Config client calls Django's REST API
3. **TTL-based caching**: Config is cached for 5 minutes (configurable)
4. **Fail-safe**: If Django is temporarily down, FastAPI uses cached data

```
Django Admin → MySQL 8.0 → Django REST API → HTTP → FastAPI Cache
     ↑                                                    ↓
   Edits                                            AI Service
```

## 🧪 Testing

### Test Chat API

```bash
# Beauty advice request
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "How do I apply eyeliner?"}'

# App support request
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "How do I book an appointment?"}'

# Out of scope request
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "What is the weather today?"}'
```

### Test Config API

```bash
# Get concerns
curl http://localhost:8001/api/config/concerns/

# Get products
curl http://localhost:8001/api/config/products/
```

## 📊 Sponsored Product Logic

The sponsor engine uses **deterministic business rules** (no AI):

1. ✅ Concern must exist AND be active
2. ✅ Confidence >= concern's threshold
3. ✅ Product must match concern
4. ✅ Product sponsor must be active
5. ✅ Product must support user's region
6. ✅ Sponsor must have budget remaining
7. ✅ Highest tier sponsor wins (tier 1 > tier 2 > tier 3)

**If ANY rule fails → NO PRODUCT SHOWN** (safe fallback)

## 🔒 Security Notes

For production:

1. Change `DJANGO_SECRET_KEY`
2. Change admin password
3. Set `DJANGO_DEBUG=False`
4. Configure proper `ALLOWED_HOSTS`
5. Use strong MySQL passwords
6. Enable HTTPS
7. Configure proper CORS origins
8. Restrict MySQL port (don't expose publicly)
9. Use environment secrets management (AWS Secrets Manager, etc.)

## 🐛 Troubleshooting

### MySQL Connection Issues

**Problem:** Django can't connect to MySQL
```
django.db.utils.OperationalError: (2002, "Can't connect to MySQL server")
```

**Solution:**
1. Ensure MySQL container is running: `docker-compose ps`
2. Check MySQL healthcheck: `docker-compose logs mysql`
3. Wait 30 seconds for MySQL to initialize fully
4. Verify credentials match in docker-compose.yml

### Migration Errors

**Problem:** Migration fails with table already exists
```
django.db.utils.ProgrammingError: (1050, "Table 'concerns_concern' already exists")
```

**Solution:**
```bash
# Reset migrations (DEVELOPMENT ONLY - destroys data!)
docker-compose down -v
docker-compose up --build
```

### Charset Issues

**Problem:** Unicode characters not saving correctly

**Solution:** Already configured with `utf8mb4` charset in:
- MySQL container command
- Django settings.py OPTIONS

### Container Startup Order

**Problem:** Django starts before MySQL is ready

**Solution:** Already handled via:
- MySQL healthcheck in docker-compose.yml
- Python-based MySQL wait loop in Dockerfile entrypoint
- `depends_on: mysql: condition: service_healthy`

## 📄 License

MIT License
