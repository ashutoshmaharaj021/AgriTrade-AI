# AI Prompts Documentation — AgriTrade AI

The `prompts/` directory is intended to organize and document the prompts used for AI-powered quotation processing in AgriTrade AI.

The project uses the Nexus AI API with the Gemma 4 E2B model for supported information extraction tasks.

Prompt design is important because the AI system must convert unstructured quotation information into structured data that can be validated and processed by the backend.

## 🎯 Purpose

The prompt layer is intended to support:

- Extracting quotation information from text.
- Extracting quotation information from uploaded images.
- Identifying buyer and crop information.
- Identifying quoted prices and their units.
- Extracting grading deductions.
- Identifying commission and other expenses.
- Producing structured responses for backend parsing.

## 📂 Prompt Categories

| Category | Purpose |
|---|---|
| Text Extraction | Extracts structured quotation details from textual input. |
| Image Extraction | Identifies quotation fields from uploaded images. |
| Structured Output | Guides the model towards a consistent JSON response format. |
| Validation Support | Helps identify missing or ambiguous information. |

These categories describe the prompt documentation structure and should not be interpreted as separate implemented prompt files unless those files exist.

## 📋 Prompt Design Principles

1. Use clear and specific instructions.
2. Request structured responses.
3. Preserve the original meaning of quotation values.
4. Do not invent missing financial information.
5. Distinguish between missing values and explicitly stated zero values.
6. Identify unsupported or ambiguous units.
7. Avoid performing financial calculations through the language model.
8. Leave final validation and financial calculations to Python.

## 🔄 Prompt Processing Workflow

```text
User Input
    |
    v
Prompt Construction
    |
    v
Nexus AI API
    |
    v
Gemma 4 E2B
    |
    v
Structured AI Response
    |
    v
Backend JSON Parser
    |
    v
Pydantic Validation
```

## 📊 Prompt Evaluation

Prompt quality can be evaluated using:

- Extraction completeness.
- Field-level correctness.
- JSON validity.
- Handling of missing information.
- Handling of ambiguous quotations.
- Consistency across different input formats.
- Resistance to misleading instructions in uploaded content.

Evaluation results should be documented only after actual tests have been executed.

## 📁 Suggested Organization

```text
prompts/
│
├── README.md
├── text_extraction.md
├── image_extraction.md
└── output_schema.md
```

The additional files should be created only when the corresponding prompts have been collected from the actual application.

## ⚠️ Important Considerations

AI extraction is not guaranteed to be error-free.

All extracted financial information should pass backend validation and, where appropriate, human verification before being used for decision-making.