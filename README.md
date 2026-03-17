# 📘 PDF Tools — A Production‑Grade PDF Scanning & Metadata Extraction Library

**PDF Tools** is a robust, configurable, and enterprise‑ready Python library for scanning folders of PDF files, extracting metadata, and exporting results in clean tabular formats.  
It is designed with real‑world insurance and banking workflows in mind, emphasizing:

- 🔧 Workflow automation  
- 📦 Reusable package architecture  
- 🧩 Multi‑layer configuration (default, global, project‑local)  
- 📝 Structured JSON logging with timestamped rotation  
- 🧪 Comprehensive pytest test suite  
- 🧱 Clean, maintainable, production‑grade code  

This project demonstrates how to build a real‑world Python package that behaves like internal tools used across enterprise engineering teams.

---

## 🚀 Key Features

### 🔍 PDF Metadata Extraction
Extracts essential metadata from PDFs, including:

- File name  
- File size (MB)  
- Page count  
- Author  
- Creation date  
- Processing status (OK / ERROR)

### 📁 Folder Scanning
Supports:

- Single‑folder scanning  
- Recursive scanning  
- Automatic detection of PDF files  
- Graceful handling of corrupted PDFs  

### ⚙️ Three‑Level Configuration System
Configuration is merged in this order:

1. **Package default config**  
2. **Global user config** (`~/.pdfscan/config.yaml`)  
3. **Project‑local config** (`./pdfscan.yaml`)  

This mirrors the behavior of tools like `pytest`, `black`, and `pip`.

### 📝 Structured JSON Logging
- JSON‑formatted logs  
- Timestamped rotating log files  
- Automatic log directory creation  
- No console noise unless explicitly enabled  

### 🧪 Automated Testing (pytest)
Includes tests for:

- Scanner logic  
- Mocked PDF metadata extraction  
- Error handling  
- Config merging  
- Logging setup  
- JSON formatting  

---

## 🧱 Project Structure

```
pdf_tools/
│
├── src/
│   └── pdf_tools/
│       ├── cli.py
│       ├── scanner.py
│       ├── config.py
│       ├── logging_setup.py
│       ├── default_config.yaml
│       └── __init__.py
│
└── tests/
    ├── test_scanner.py
    ├── test_scanner_metadata.py
    ├── test_config.py
    ├── test_logging.py
    └── conftest.py
```

---

## ⚙️ Configuration System

### 📦 Default Config (bundled with package)
`src/pdf_tools/default_config.yaml`

```yaml
logging:
  log_file: pdfscan.log
  max_bytes: 5000000
  backup_count: 5
  level: INFO
```

### 🌐 Global User Config
`~/.pdfscan/config.yaml`

### 📁 Project‑Local Config
`./pdfscan.yaml`

---

## 🧪 Running Tests

```
pytest -v
```

---

## 🧩 Example Usage (Library)

```python
from pdf_tools.scanner import scan_pdf_folder

results = scan_pdf_folder("documents/", recursive=True)
for item in results:
    print(item["file_name"], item["pages"])
```

---

## 🖥️ Example Usage (CLI)

```
pdfscan ./documents -o results.xlsx
```

---

## 🧠 Design Philosophy

This project is built with the same principles used in enterprise engineering:

- Predictability  
- Configurability  
- Observability  
- Testability  
- Reusability  

It reflects a deep understanding of Python packaging, workflow automation, and real‑world system design.

---

## 👤 Author

**Rohit**  
Business Systems Analyst & Systems Architect  
Focused on Python, Data Science, and workflow automation for insurance analytics.

---

## 🤝 Acknowledgements

This project was developed collaboratively with the assistance of **Microsoft Copilot**, which supported architectural decisions, configuration design, logging strategy, and test scaffolding.
