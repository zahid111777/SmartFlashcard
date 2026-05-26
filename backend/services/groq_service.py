import json
import os
import httpx
from groq import Groq
from openai import OpenAI
import google.genai as genai
from typing import Optional
import logging

logger = logging.getLogger(__name__)

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
OPENROUTER_MODELS_STR = os.getenv("OPENROUTER_MODELS", "meta-llama/llama-3.3-70b-instruct:free,deepseek/deepseek-r1-distill-llama-70b:free,google/gemini-2.0-flash-exp:free,mistralai/mistral-small-3.1-24b-instruct:free")
OPENROUTER_MODELS = [m.strip() for m in OPENROUTER_MODELS_STR.split(",") if m.strip()]


def _call_groq(prompt: str) -> Optional[str]:
    if not GROQ_API_KEY:
        return None
    try:
        client = Groq(api_key=GROQ_API_KEY)
        resp = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            max_tokens=4096,
        )
        return resp.choices[0].message.content
    except Exception as e:
        logger.warning(f"Groq failed: {e}")
        return None


def _call_openai(prompt: str) -> Optional[str]:
    if not OPENAI_API_KEY:
        return None
    try:
        client = OpenAI(api_key=OPENAI_API_KEY)
        resp = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            max_tokens=4096,
        )
        return resp.choices[0].message.content
    except Exception as e:
        logger.warning(f"OpenAI failed: {e}")
        return None


def _call_gemini(prompt: str) -> Optional[str]:
    if not GEMINI_API_KEY:
        return None
    try:
        client = genai.Client(api_key=GEMINI_API_KEY)
        resp = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt,
        )
        return resp.text
    except Exception as e:
        logger.warning(f"Gemini failed: {e}")
        return None


def _call_openrouter(prompt: str) -> Optional[str]:
    for model_name in OPENROUTER_MODELS:
        try:
            headers = {
                "Content-Type": "application/json",
            }
            if OPENROUTER_API_KEY:
                headers["Authorization"] = f"Bearer {OPENROUTER_API_KEY}"
            resp = httpx.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers=headers,
                json={
                    "model": model_name,
                    "messages": [{"role": "user", "content": prompt}],
                    "temperature": 0.3,
                    "max_tokens": 4096,
                },
                timeout=120,
            )
            if resp.status_code == 200:
                data = resp.json()
                content = data["choices"][0]["message"]["content"]
                if content:
                    return content
            logger.warning(f"OpenRouter model {model_name} returned status {resp.status_code}")
        except Exception as e:
            logger.warning(f"OpenRouter model {model_name} failed: {e}")
            continue
    return None


# Provider metadata for display
PROVIDER_INFO = {
    "Groq": {"provider": "Groq", "model": GROQ_MODEL, "type": "open-source", "note": "Llama 3.3 70B via Groq cloud"},
    "OpenAI": {"provider": "OpenAI", "model": OPENAI_MODEL, "type": "closed-source", "note": "OpenAI proprietary model"},
    "Gemini": {"provider": "Google Gemini", "model": GEMINI_MODEL, "type": "closed-source", "note": "Google proprietary model"},
    "OpenRouter": {"provider": "OpenRouter", "model": "free-tier", "type": "open-source", "note": "Free open-source models via OpenRouter"},
}

# Tracks which provider was used for each task in the current generation
llm_usage_log: list[dict] = []


def call_llm(prompt: str, task_name: str = "unknown") -> str:
    providers = [
        ("Groq", _call_groq),
        ("OpenAI", _call_openai),
        ("Gemini", _call_gemini),
        ("OpenRouter", _call_openrouter),
    ]
    tried = []
    for name, fn in providers:
        tried.append(name)
        result = fn(prompt)
        if result:
            info = PROVIDER_INFO[name].copy()
            info["task"] = task_name
            info["tried"] = tried.copy()
            llm_usage_log.append(info)
            logger.info(f"[{task_name}] LLM response from {name} ({info['type']}) — tried: {tried}")
            return result
    raise RuntimeError("All LLM providers failed")


def _extract_json(text: str):
    text = text.strip()
    if text.startswith("```"):
        lines = text.split("\n")
        lines = [l for l in lines if not l.strip().startswith("```")]
        text = "\n".join(lines)
    text = text.strip()
    start = text.find("[") if text.find("[") < text.find("{") or text.find("{") == -1 else text.find("{")
    if start == -1:
        start = 0
    end = max(text.rfind("]"), text.rfind("}"))
    if end == -1:
        end = len(text)
    return json.loads(text[start:end + 1])


def generate_flashcards(extracted_text: str) -> list:
    prompt = f"""Read the following text and generate 15 to 25 flashcards. Each flashcard has:
- "front": a term or question
- "back": a definition or answer
- "difficulty": "easy", "medium", or "hard" based on concept complexity

Return ONLY a valid JSON array. No markdown, no explanation, no backticks.

Text:
{extracted_text[:8000]}"""
    for attempt in range(2):
        result = call_llm(prompt, task_name="Flashcard Generation")
        try:
            return _extract_json(result)
        except (json.JSONDecodeError, Exception) as e:
            logger.warning(f"Flashcard parse attempt {attempt + 1} failed: {e}")
    raise RuntimeError("Failed to generate flashcards")


def generate_mcq(extracted_text: str) -> list:
    prompt = f"""Read the following text and generate 10 multiple choice questions. Each question has:
- "question_text": the question
- "option_a": option A
- "option_b": option B
- "option_c": option C
- "option_d": option D
- "correct_answer": the correct option letter (A, B, C, or D)
- "explanation": why the answer is correct (1-2 sentences)

Return ONLY a valid JSON array. No markdown, no explanation, no backticks.

Text:
{extracted_text[:8000]}"""
    for attempt in range(2):
        result = call_llm(prompt, task_name="MCQ Generation")
        try:
            return _extract_json(result)
        except Exception as e:
            logger.warning(f"MCQ parse attempt {attempt + 1} failed: {e}")
    raise RuntimeError("Failed to generate MCQs")


def generate_short_answer(extracted_text: str) -> list:
    prompt = f"""Read the following text and generate 5 short answer questions that test deeper understanding. Each has:
- "question_text": the question
- "correct_answer": a model answer of 2-3 sentences
- "explanation": brief explanation

Return ONLY a valid JSON array. No markdown, no explanation, no backticks.

Text:
{extracted_text[:8000]}"""
    for attempt in range(2):
        result = call_llm(prompt, task_name="Short Answer Generation")
        try:
            return _extract_json(result)
        except Exception as e:
            logger.warning(f"Short answer parse attempt {attempt + 1} failed: {e}")
    raise RuntimeError("Failed to generate short answer questions")


def generate_true_false(extracted_text: str) -> list:
    prompt = f"""Read the following text and generate 5 true/false statements. Each has:
- "question_text": a statement
- "correct_answer": "True" or "False"
- "explanation": one sentence explanation

Return ONLY a valid JSON array. No markdown, no explanation, no backticks.

Text:
{extracted_text[:8000]}"""
    for attempt in range(2):
        result = call_llm(prompt, task_name="True/False Generation")
        try:
            return _extract_json(result)
        except Exception as e:
            logger.warning(f"True/false parse attempt {attempt + 1} failed: {e}")
    raise RuntimeError("Failed to generate true/false questions")


def generate_concept_map(extracted_text: str) -> dict:
    prompt = f"""Read the following text and identify 8 to 12 main concepts and the relationships between them.
Return a JSON object with:
- "nodes": list of concept label strings
- "edges": list of objects with "source", "target", and "label" (describing the relationship)

Return ONLY valid JSON. No markdown, no explanation, no backticks.

Text:
{extracted_text[:8000]}"""
    for attempt in range(2):
        result = call_llm(prompt, task_name="Concept Map Generation")
        try:
            data = _extract_json(result)
            if isinstance(data, dict) and "nodes" in data and "edges" in data:
                return data
        except Exception as e:
            logger.warning(f"Concept map parse attempt {attempt + 1} failed: {e}")
    raise RuntimeError("Failed to generate concept map")


def evaluate_short_answer(question: str, model_answer: str, student_answer: str) -> dict:
    prompt = f"""You are grading a student's short answer. Compare the student's answer against the model answer.

Question: {question}
Model Answer: {model_answer}
Student's Answer: {student_answer}

Return ONLY valid JSON with:
- "score": 0, 0.5, or 1
- "feedback": brief feedback (1-2 sentences)

No markdown, no backticks."""
    result = call_llm(prompt, task_name="Short Answer Evaluation")
    try:
        return _extract_json(result)
    except Exception:
        return {"score": 0, "feedback": "Could not evaluate answer."}
