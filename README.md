# 🌾 AgriTrade AI
### AI-Powered Farmer Cooperative Sale Decision Support System

AgriTrade AI is a multimodal AI-powered decision-support application designed to help Farmer Producer Organisations (FPOs) and farmer cooperatives evaluate agricultural selling offers.

The platform extracts quotation information from images and text, standardizes different pricing units, calculates net financial realization, and compares multiple offers to help users make more informed selling decisions.

## 🎯 Problem Statement

FPO managers frequently receive selling quotations from different buyers and mandis. These quotations may contain different pricing units, grading deductions, transportation charges, commissions, and additional expenses.

Comparing only the quoted selling price can result in misleading decisions.

AgriTrade AI addresses this challenge by converting quotation information into a standardized format and evaluating offers based on their financial realization.

## 🚀 Key Features

- **AI-Powered Image Extraction:** Extracts structured quotation information from uploaded images.
- **Text-Based Quotation Processing:** Processes quotation details provided as text.
- **Manual Offer Management:** Allows users to enter and manage selling offers manually.
- **Unit Normalization:** Converts prices between ₹/kg, ₹/quintal, and ₹/tonne.
- **Financial Calculations:** Calculates gross realization, grading deductions, commissions, transportation, and other expenses.
- **Net Realization Analysis:** Calculates the expected net amount after applicable deductions.
- **Offer Comparison:** Compares multiple selling opportunities using calculated financial values.
- **Interactive Visualization:** Presents comparison results through charts and tables.
- **Data Persistence:** Uses SQLite to store and retrieve offer records.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application logic |
| Streamlit | Interactive web interface |
| Nexus AI API | AI model integration |
| Gemma 4 E2B | Quotation information extraction |
| OpenAI Python SDK | API communication |
| Pydantic | Data validation and structured models |
| SQLite | Local database |
| Pandas | Data processing |
| Altair | Data visualization |
| Decimal | Accurate financial arithmetic |

## 🏗️ Project Architecture

The application follows a modular architecture.

```text
AgriTrade AI
│
├── Streamlit Frontend
│   └── app.py
│
├── Backend Services
│   ├── AI Extraction
│   ├── JSON Parsing
│   ├── Data Validation
│   ├── Unit Conversion
│   ├── Expense Conversion
│   ├── Financial Calculation
│   ├── Offer Comparison
│   └── Database Management
│
├── Evaluation
│   ├── Functional Evaluations
│   └── Security Evaluations
│
└── SQLite Database
    └── agritrade.db
```

## 💰 Financial Calculation Model

The application evaluates selling offers using deterministic Python calculations.

**Gross Realization**

Gross Realization = Quantity (quintals) × Price per Quintal

**Grading Loss**

Grading Loss = Gross Realization × Grading Deduction (%) / 100

**Net Realization**

Net Realization = Gross Realization − Grading Loss − Commission − Transportation − Loading/Unloading − Other Costs

The application distinguishes between known and missing financial information instead of silently treating unknown expenses as zero.

## 📂 Repository Structure

```text
AgriTrade-AI-Starter/
│
├── app.py
├── requirements.txt
├── README.md
├── DESIGN.md
├── .gitignore
│
├── backend/
│   ├── README.md
│   └── [Backend Python modules]
│
├── prompts/
│   └── README.md
│
├── eval/
│   ├── agritrade_functional_evals.json
│   ├── agritrade_security_evals.json
│   └── evaluation_run_template.json
│
├── evidence/
│   └── README.md
│
└── .streamlit/
    └── config.toml
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/ashutoshmaharaj021/AgriTrade-AI.git
```

### 2. Navigate into the project directory

```bash
cd AgriTrade-AI
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

### 4. Activate the virtual environment

Windows:

```bash
.venv\Scripts\activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure environment variables

Create a `.env` file in the project root:

```env
NEXUS_API_KEY=your_actual_api_key
NEXUS_BASE_URL=your_actual_base_url
```

Never commit API credentials to GitHub.

### 7. Run the application

```bash
python -m streamlit run app.py
```

The application will open in your browser.

## 🧪 Evaluation

The repository contains evaluation specifications for:

- Functional testing.
- Unit conversion.
- Financial calculation validation.
- Offer comparison.
- Input validation.
- AI response handling.
- Security and robustness considerations.

Refer to the `eval/` directory for evaluation scenarios and records.

Test specifications should not be interpreted as proof that every test has passed.

## 🔐 Security Considerations

- API credentials are maintained outside the source code.
- Structured responses are validated before financial processing.
- Financial calculations are performed using application logic.
- Missing financial information is not automatically assumed to be zero.
- Uploaded quotation information should be reviewed before making decisions.

## 🌐 Deployment

The application is designed for deployment using Streamlit Community Cloud.

**Live Application:** [Add your deployment URL after successful deployment]

**GitHub Repository:**  
https://github.com/ashutoshmaharaj021/AgriTrade-AI

Note: The current SQLite implementation is intended for prototype use. Reliable long-term cloud persistence requires a hosted database.

## 🔮 Future Scope

- Voice-based interaction.
- Multilingual support.
- Integration with live mandi prices.
- Hosted database integration.
- Advanced analytics.
- User authentication and role management.
- Improved quotation verification and audit trails.

## 👨‍💻 Project Developer

**Ashutosh Maharaj**

GitHub: [ashutoshmaharaj021](https://github.com/ashutoshmaharaj021)

---

*AgriTrade AI — Making agricultural selling decisions more transparent through AI and data-driven analysis.*