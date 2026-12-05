# Backend Documentation — AgriTrade AI

The `backend/` directory contains the core application logic of AgriTrade AI.

It follows a modular architecture in which separate Python modules handle AI integration, quotation extraction, data validation, unit conversion, financial calculations, offer comparison, and database operations.

## 🏗️ Backend Responsibilities

The backend is responsible for:

1. Processing quotation information.
2. Extracting structured information using AI.
3. Validating extracted data.
4. Converting prices and quantities into standardized units.
5. Calculating financial realization.
6. Comparing selling offers.
7. Managing persistent offer records.

## 📦 Module Overview

The following describes the intended responsibilities of the corresponding modules. Refer to each source file for its exact implementation.

| Module | Responsibility |
|---|---|
| `nexus_client.py` | Configures communication with the Nexus AI API. |
| `image_extractor.py` | Processes quotation images using the AI service. |
| `text_extractor.py` | Processes quotation information provided as text. |
| `quote_parser.py` | Parses and validates structured quotation responses. |
| `quote_service.py` | Coordinates quotation extraction and parsing. |
| `quotation_offer_service.py` | Converts extracted quotation data into offer objects. |
| `data_models.py` | Defines structured application data models. |
| `unit_converter.py` | Handles price and quantity unit normalization. |
| `expense_converter.py` | Handles supported expense conversions. |
| `calculation_engine.py` | Performs financial realization calculations. |
| `comparison_engine.py` | Handles offer comparison logic. |
| `decision_service.py` | Coordinates offer processing and comparison services. |
| `database.py` | Creates and manages SQLite database connections and tables. |
| `offer_repository.py` | Provides offer storage and retrieval operations. |

## 🔄 General Backend Workflow

```text
User Input
    |
    v
Quotation Extraction
    |
    v
Structured Response
    |
    v
JSON Parsing
    |
    v
Pydantic Validation
    |
    v
Offer Conversion
    |
    v
Unit Normalization
    |
    v
Financial Calculations
    |
    v
Offer Comparison
    |
    v
Results Returned to Streamlit
```

## 🤖 AI Integration

AgriTrade AI uses the Nexus AI API with the Gemma 4 E2B model for supported quotation information extraction tasks.

The application uses an OpenAI-compatible Python SDK to communicate with the API.

AI is responsible for extracting information from unstructured inputs.

The backend application is responsible for validating the extracted information and performing financial calculations.

## 💰 Financial Calculation Approach

The financial calculation engine uses deterministic Python logic.

Important calculations include:

- Gross realization.
- Grading deduction.
- Commission.
- Transportation expenses.
- Loading and unloading expenses.
- Additional costs.
- Net realization.
- Net realization per quintal.

Python's Decimal module is used where applicable to maintain financial calculation precision.

## 🗄️ Database Integration

AgriTrade AI uses SQLite for local offer persistence.

The database layer manages the offer records, while the repository layer provides operations such as:

- Saving an offer.
- Loading stored offers.
- Deleting an offer.
- Clearing all offers.

## 🧩 Design Principles

- Separation of responsibilities.
- Reusable Python modules.
- Structured data validation.
- Deterministic financial calculations.
- Explicit handling of missing information.
- Separation of AI extraction and financial computation.

## ⚠️ Important Note

The AI-generated extraction output should not be treated as automatically verified financial information.

Extracted quotation details should be reviewed, especially when information is incomplete or ambiguous.

The backend is designed to support decision-making rather than independently authorize agricultural transactions.