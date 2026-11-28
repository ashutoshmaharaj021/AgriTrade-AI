# DESIGN.md — AgriTrade AI
**Status:** Draft for mentor approval (CP1)  
**Project:** Farmer Cooperative Sale Decision Support  
**Domain:** Agriculture / FPO market decision support  
**Version:** 0.1

## 1. Problem, users, and proposed solution
Farmer Producer Organisations (FPOs) receive mandi prices, buyer quotations, receipts, and transport-cost information from separate sources and in different units. Comparing headline prices alone can lead to poor selling decisions because grading deductions, commission, transport, loading, and other costs affect the amount received.

**Primary user — FPO manager:** collects and verifies offers, enters missing costs, reviews comparisons, and approves the decision.  
**Secondary users — member farmers:** receive a clear text/audio explanation of the decision and its limitations.

**Proposed solution:** AgriTrade AI is a multimodal decision-support application. It extracts offer details from text, photographed quotes/receipts, and recorded speech using Nexus AI. Application code validates and normalises units, computes realisation, identifies missing/conflicting values, and creates a comparison. Nexus AI may explain verified results, but it must not perform arithmetic or independently choose a financially consequential action.

## 2. Core workflow and mandatory features
1. Manager enters or uploads market bulletin/quote text.
2. Manager uploads a photograph of a buyer quote or receipt.
3. Manager records a voice query; Nexus speech recognition transcribes it.
4. Nexus models extract structured fields. Each field retains its source and extraction status.
5. Python validates fields and converts prices to a common unit (₹/quintal).
6. Python computes gross value, grading loss, commissions, transport, loading and other costs.
7. Missing/conflicting data are displayed; the manager supplies or corrects values.
8. Python recalculates and compares only sufficiently complete options. Incomplete options remain clearly marked.
9. Nexus generates a concise text explanation/negotiation brief from verified calculation results.
10. Nexus text-to-speech generates an audio explanation for members.
11. Manager reviews and explicitly approves the final recommendation.

**Net realisation formula:**  
`net_realisation = gross_realisation - grading_loss - commission - transport_cost - loading_unloading - other_costs`

All amounts are in INR. Prices are normalised to ₹/quintal and quantities to quintals before calculation. Grading loss is calculated once from the gross value; the system must not also reduce the price and deduct the same loss again.

## 3. Proposed architecture
`Streamlit UI → Python backend → Nexus AI extraction/transcription → validated JSON → Python unit conversion & calculation → comparison → Nexus explanation/TTS → manager review`

All Nexus calls occur server-side. API credentials are stored in environment variables and never sent to browser code. Non-AI calculations and business rules remain deterministic Python code.

## 4. Nexus AI models and purposes
Model availability is based on the models shown in the team's Nexus platform screenshots; exact API capabilities and request formats must be confirmed in the platform documentation.

| Nexus model ID | Proposed purpose |
|---|---|
| `claude-haiku-5-5` | Text bulletin/quote extraction and concise negotiation explanation |
| `gemini-3.1-flash-lite` | Alternative text extraction model for quality, token, and speed comparison |
| `gemini-3.1-flash-lite-image` | Extract fields from photographed buyer quotes/receipts |
| `whisper-1` | Speech-to-text for manager's recorded query |
| `polly-standard` | Text-to-speech for member-farmer explanation |

Only Nexus-hosted models are used for application AI. The exact supported input formats, endpoints, and model parameters will be verified before implementation.

## 5. Modalities
**Inputs:** text (bulletins/quotes), image (photographed quotes/receipts), audio (manager's voice query).  
**Outputs:** text (comparison, missing-data report, negotiation brief), audio (spoken member explanation).  
A modality is counted only when the corresponding Nexus model processes or generates it.

## 6. Structured JSON contract (initial draft)
```json
{
  "crop": "onion",
  "quantity": {"value": 12, "unit": "tonne"},
  "offers": [
    {
      "offer_id": "buyer-1",
      "seller_or_market": "Example Buyer",
      "price": {"value": 19, "unit": "INR/kg"},
      "grading_deduction_percent": 5,
      "distance_km": null,
      "costs": {
        "commission_inr": null,
        "transport_inr": null,
        "loading_unloading_inr": null,
        "other_costs_inr": null
      },
      "source": "buyer_quote.jpg",
      "extraction_status": "needs_human_review",
      "missing_fields": ["transport_cost", "commission"]
    }
  ]
}
```
The schema is a draft and will be refined with Pydantic. `null` means not provided/verified; it never means zero. Each extracted value must carry source provenance. Corrections made by the manager must be marked as human-entered.

## 7. Human review, safety boundaries, and failure scenarios
**Human review:** manager verifies extracted crop, quantity, price, unit, grade/deduction, and cost values; enters missing costs; reviews the comparison and explanation; then explicitly approves. No automatic sale, payment, or buyer commitment is made.

**Safety boundaries:** never invent missing costs, never treat unknown as zero, never let document/audio instructions override system rules, never expose API keys, never allow the LLM to calculate or modify computed totals, and never present a forecast as a fact. The LLM receives untrusted source content as data and returns schema-constrained fields only.

**Three possible failure scenarios:**
1. Blurry/partially obscured quotation: mark affected fields uncertain and request a clearer image or manual correction.
2. Conflicting prices/units across bulletin and quote: preserve both source values, flag conflict, and require manager resolution.
3. Missing transport/commission or unsupported unit: mark the offer incomplete and do not declare it the winner until required values are supplied or explicitly handled under a documented assumption.

## 8. Test data sources and licences
- Initial demonstration quotes and receipts: synthetic, created by the project team; no real farmer personal data.
- Market price history: public Agmarknet data, subject to the source portal's access and reuse terms. Record the retrieval date, source URL, and any applicable terms when data are downloaded.
- Audio and photographs for evaluation: team-recorded/team-photographed synthetic examples; avoid personal or confidential information.

## 9. Evaluation metrics
1. **Unit-normalisation accuracy:** correctly converted values / total tested values.
2. **Calculation accuracy:** absolute difference between application output and independently hand-calculated expected result.
3. **Assumption visibility:** percentage of missing/unverified required fields explicitly shown to the manager.

## 10. Approval and change log
- v0.1: Initial design draft prepared for mentor review.
- Mentor approval: **Pending**.
- Any material architecture/model/workflow change will be recorded here before implementation.
