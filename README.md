# DataSherlock 🔍

**Data Integrity & Debugging Engine** - Analyze CSV/JSON datasets for quality issues with AI-powered explanations.

[![FastAPI](https://img.shields.io/badge/FastAPI-0.110.0-009688?style=flat&logo=fastapi)](https://fastapi.tiangolo.com/)
[![Python](https://img.shields.io/badge/Python-3.13-3776AB?style=flat&logo=python)](https://www.python.org/)
[![MongoDB](https://img.shields.io/badge/MongoDB-Atlas-13AA52?style=flat&logo=mongodb)](https://www.mongodb.com/cloud/atlas)
[![License](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

## 🚀 Features

- **CSV/JSON Upload & Analysis** - Upload files and get instant quality reports
- **8 Data Integrity Checks**
  - Missing values detection
  - Duplicate row identification
  - Type consistency validation
  - Negative value detection
  - Statistical outlier detection (IQR)
  - Invalid email and date format detection
  - Empty column identification
  
- **Integrity Scoring** - Percentage-based quality score with severity levels (Critical, Warning, Info)
- **AI-Powered Debugging** - Get AI-generated explanations via Hugging Face (optional)
- **MongoDB Storage** - Persistent report storage and scan history
- **Production-Ready** - Built with FastAPI, async/await patterns, comprehensive error handling
- **Interactive API Docs** - Swagger UI and ReDoc available out of the box

## 📋 Prerequisites

- **Python 3.10+** (tested with Python 3.13)
- **MongoDB Atlas Account** ([Get free tier](https://www.mongodb.com/cloud/atlas))
- **Hugging Face API Key** (optional - for AI explanations) - [Get key](https://huggingface.co/settings/tokens)

## 🔧 Installation

### 1. Clone Repository
```bash
git clone https://github.com/yourusername/DataSherlock.git
cd DataSherlock
```

### 2. Create Virtual Environment
```bash
# Windows
python -m venv .venv
.\.venv\Scripts\activate

# macOS/Linux
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment
```bash
cp .env.example .env
```

Edit `.env` with your configuration:
```env
# MongoDB Atlas Connection
MONGODB_URI=mongodb+srv://username:password@cluster0.xxxxx.mongodb.net/?appName=Cluster0
MONGODB_DB_NAME=datasherlock

# Hugging Face (Optional)
HF_API_KEY=hf_xxxxxxxxxxxxxxxxxxxxxx
HF_MODEL=mistralai/Mistral-7B-Instruct-v0.2
HF_API_URL=https://api-inference.huggingface.co/models

# Logging
LOG_LEVEL=INFO
```

## 🎯 Quick Start

### Start the Server
```bash
uvicorn app.main:app --reload
```

**Output:**
```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     MongoDB connection verified
```

### Access the API

- **Swagger UI (Interactive Docs):** http://localhost:8000/docs
- **ReDoc (Alternative Docs):** http://localhost:8000/redoc
- **OpenAPI Schema:** http://localhost:8000/openapi.json

### Upload Your First File

#### Using Swagger UI
1. Navigate to http://localhost:8000/docs
2. Click on **POST /upload**
3. Click "Try it out"
4. Select your CSV or JSON file
5. Click "Execute"

#### Using cURL
```bash
curl -X 'POST' \
  'http://127.0.0.1:8000/upload' \
  -H 'accept: application/json' \
  -H 'Content-Type: multipart/form-data' \
  -F 'file=@data.csv;type=text/csv'
```

#### Using Python
```python
import httpx

with open('data.csv', 'rb') as f:
    files = {'file': ('data.csv', f, 'text/csv')}
    response = httpx.post('http://127.0.0.1:8000/upload', files=files)
    print(response.json())
```

## 📚 API Reference

### `GET /`
Health check and API status
```json
{
  "success": true,
  "message": "DataSherlock API"
}
```

### `GET /health`
Server health status
```json
{
  "success": true,
  "status": "ok"
}
```

### `POST /upload`
Upload and analyze CSV/JSON file

**Request:**
```bash
multipart/form-data: file
```

**Response:**
```json
{
  "success": true,
  "scan_id": "6994046728436d00b88bba5e",
  "metadata": {
    "file_name": "data.csv",
    "file_type": "csv",
    "columns": ["id", "name", "email"],
    "row_count": 100
  },
  "summary": {
    "total_rows": 100,
    "total_issues": 5,
    "issues_by_severity": {
      "critical": 1,
      "warning": 3,
      "info": 1
    },
    "integrity_score": 85,
    "created_at": "2026-02-17T05:53:11.944156"
  },
  "issues": [
    {
      "issue_type": "missing_values",
      "severity": "warning",
      "column": "email",
      "count": 2,
      "message": "2 missing values detected in email."
    }
  ],
  "ai_explanation": "...",
  "created_at": "2026-02-17T05:53:11.944156"
}
```

### `GET /report/{scan_id}`
Retrieve a specific report from database

**Response:** Same as upload response

### `GET /history`
Get scan history (last 50 scans)

**Response:**
```json
{
  "success": true,
  "count": 15,
  "reports": [...]
}
```

## 📊 Data Quality Issues Explained

| Issue Type | Severity | Description | Example |
|------------|----------|-------------|---------|
| **missing_values** | Warning | NULL or empty cells in column | Empty email field |
| **duplicate_rows** | Critical | Identical rows found | Same user record twice |
| **inconsistent_types** | Warning | Column type validation failed | "age": "abc" instead of number |
| **negative_values** | Warning | Suspicious negative numbers | salary: -5000 |
| **outliers** | Info | Statistical outliers (IQR method) | Salary: 999,999,999 |
| **invalid_email** | Warning | Invalid email format | "bob@example" (no TLD) |
| **invalid_date** | Warning | Invalid date format | "2023-13-01" (month 13) |
| **empty_columns** | Info | Column with all NULL values | Entire column empty |

## 🧪 Testing

Run the integration test suite:
```bash
python test_integration.py
```

Tests verify:
- ✅ Health check endpoint
- ✅ Root endpoint
- ✅ OpenAPI schema generation
- ✅ CSV upload and analysis
- ✅ JSON upload and analysis
- ✅ Report retrieval from database
- ✅ Scan history retrieval

## 📁 Project Structure

```
DataSherlock/
├── app/
│   ├── main.py                 # FastAPI app and event handlers
│   ├── config.py              # Settings from environment variables
│   ├── database/
│   │   └── mongo.py           # MongoDB client and collection management
│   ├── routes/
│   │   ├── health.py          # Health check endpoints
│   │   ├── upload.py          # File upload and analysis
│   │   └── reports.py         # Report retrieval and history
│   ├── services/
│   │   ├── ingestion.py       # CSV/JSON parsing
│   │   ├── analysis.py        # Data integrity checks
│   │   ├── reporting.py       # Summary and scoring
│   │   └── ai_explainer.py    # Hugging Face integration
│   ├── schemas/
│   │   └── report.py          # Pydantic response models
│   ├── models/
│   │   └── report.py          # Domain models
│   └── utils/
│       ├── logging.py         # Structured logging setup
│       └── validators.py      # Data validation utilities
├── .env                       # Local environment config (not in git)
├── .env.example              # Environment template
├── .gitignore                # Git ignore rules
├── requirements.txt          # Python dependencies
├── test_integration.py       # Integration test suite
└── README.md                 # This file
```

## 🔌 Technologies Used

| Component | Version | Purpose |
|-----------|---------|---------|
| **FastAPI** | 0.110.0 | Modern async web framework |
| **Uvicorn** | Latest | ASGI server |
| **Pydantic** | 2.9.2 | Data validation and settings |
| **Motor** | 3.6.0 | Async MongoDB driver |
| **Pandas** | 2.2.3 | Data analysis and parsing |
| **httpx** | 0.27.2 | Async HTTP client (HF calls) |
| **Python** | 3.13+ | Runtime environment |

## 🛠️ Configuration

### Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `MONGODB_URI` | ✅ | - | MongoDB connection string |
| `MONGODB_DB_NAME` | ❌ | datasherlock | Database name |
| `HF_API_KEY` | ❌ | - | Hugging Face API token |
| `HF_MODEL` | ❌ | mistralai/Mistral-7B-Instruct-v0.2 | HF model ID |
| `HF_API_URL` | ❌ | https://api-inference.huggingface.co/models | HF API endpoint |
| `LOG_LEVEL` | ❌ | INFO | Logging level |

### MongoDB Atlas Setup

1. [Create account](https://www.mongodb.com/cloud/atlas)
2. Create a cluster (free tier available)
3. Create database user with strong password
4. Whitelist your IP (0.0.0.0/0 for development)
5. Get connection string: `mongodb+srv://user:pass@cluster.xxxxx.mongodb.net/`

## 📝 Example Workflow

```python
import httpx

# 1. Upload file
with open('sales_data.csv', 'rb') as f:
    files = {'file': ('sales_data.csv', f)}
    response = httpx.post('http://localhost:8000/upload', files=files)
    report = response.json()
    scan_id = report['scan_id']

# 2. View results
print(f"Integrity Score: {report['summary']['integrity_score']}%")
print(f"Issues Found: {len(report['issues'])}")

# 3. Get detailed report later
response = httpx.get(f'http://localhost:8000/report/{scan_id}')
detailed_report = response.json()

# 4. View all scans
response = httpx.get('http://localhost:8000/history')
history = response.json()
print(f"Total scans: {history['count']}")
```

## 🐛 Troubleshooting

### MongoDB Connection Error
```
"MongoDB not initialized - check connection settings"
```
**Solution:**
1. Verify `MONGODB_URI` is correct in `.env`
2. Check your IP is whitelisted in MongoDB Atlas (Network Access)
3. Ensure credentials are valid
4. Test connection in Python shell

### Port Already in Use
```
[Errno 10048] only one usage of each socket address
```
**Solution:**
```bash
# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# macOS/Linux
lsof -i :8000
kill -9 <PID>
```

### CSV Not Processing
- Ensure file is valid UTF-8 encoding
- Check columns match headers
- Verify file size < 100MB
- Try uploading sample CSV first

## 📄 API Response Codes

| Status | Meaning | Example |
|--------|---------|---------|
| 200 | Success | Upload processed successfully |
| 400 | Bad Request | Invalid file format |
| 404 | Not Found | Scan ID doesn't exist |
| 422 | Validation Error | Missing required fields |
| 500 | Server Error | Database connection failed |

## 📜 License

This project is licensed under the MIT License.

## 📞 Support

- **Issues:** [GitHub Issues](https://github.com/yourusername/DataSherlock/issues)
- **Discussions:** [GitHub Discussions](https://github.com/yourusername/DataSherlock/discussions)

## 🙏 Acknowledgments

- FastAPI for the excellent framework
- MongoDB for reliable data storage
- Hugging Face for AI model access
- Pandas for data analysis capabilities

---

**Made with ❤️ for data quality**

Last Updated: February 17, 2026
