import json

from dotenv import load_dotenv
from services.prompt import CONTRACT_ANALYSIS_PROMPT,CLAUSE_EXTRACTION_PROMPT,RISK_ASSESSMENT_PROMPT
from openai import AsyncOpenAI
from models import ClauseAnalysis, RiskFlag, AnalysisResult

load_dotenv()

client = AsyncOpenAI()


async def analyse_contract(contract_id: str, text_content: str) -> AnalysisResult:
    prompt = CONTRACT_ANALYSIS_PROMPT.format(contract_text=text_content[:15000])

    response = await client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
        max_tokens=4096,
        response_format={"type": "json_object"},
        timeout=60
    )

    content = response.choices[0].message.content
    if not content:
        raise ValueError(f"OpenAI returned an empty analysis for contract {contract_id}.")

    content = content.strip()
    if content[:7].lower() == "```json":
        content = content[7:]
    if content.startswith("```"):
        content = content[3:]
    if content.endswith("```"):
        content = content[:-3]
    content = content.strip()

    try:
        analysis_data = json.loads(content)
    except json.JSONDecodeError as error:
        raise ValueError("OpenAI returned invalid JSON analysis.") from error

    if not isinstance(analysis_data, dict):
        raise ValueError("OpenAI analysis must be a JSON object.")

    key_clauses = [
        ClauseAnalysis(**clause)
        for clause in analysis_data.get("key_clauses", [])
    ]
    risk_flags = [
        RiskFlag(**risk)
        for risk in analysis_data.get("risk_flags", [])
    ]

    result = AnalysisResult(
        contract_id=contract_id,
        summary=analysis_data.get("summary", ""),
        contract_type=analysis_data.get("contract_type", "Unknown"),
        key_clauses=key_clauses,
        risk_flags=risk_flags,
        overall_risk_level=analysis_data.get("overall_risk_level", "low"),
        recommendations=analysis_data.get("recommendations", []),
    )

    return result