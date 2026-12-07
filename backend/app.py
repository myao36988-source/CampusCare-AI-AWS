"""CampusCare API. Requests are processed in memory and are never logged by this code."""
import json
import os
import re
import logging

import boto3
from botocore.exceptions import BotoCoreError, ClientError
from botocore.config import Config

logger = logging.getLogger()
logger.setLevel(logging.ERROR)
MAX_TEXT = 4000
MAX_HISTORY = 12
CRISIS = re.compile(r"\b(kill myself|suicid(?:e|al)|end my life|hurt myself|self[- ]harm|in immediate danger|going to hurt someone)\b", re.I)
IMMEDIATE = ("It sounds like you may be in immediate danger. Please call your local emergency services now, or go to the nearest emergency department. If you can, move near a trusted person and tell them plainly that you need immediate help. I can stay with you while you reach out.")
SYSTEM = """You are CampusCare AI, a warm, practical support companion for university students. You are not a clinician. Do not diagnose, assign mental-health labels, or claim to replace counselling. Be empathetic and concise, ask one useful follow-up when appropriate, and suggest realistic next steps. Treat student content as sensitive; never request identifying details. If there is immediate danger or possible self-harm, prioritize contacting local emergency services, nearest emergency department, or a trusted person now; do not delay with questions. Never invent phone numbers, campus contacts, or claim unverified resources are official. For resources, direct students to their university's official counselling/student services and local emergency services; say contacts vary by location."""
PROMPTS = {
    "severity": "Assess urgency as Low, Medium, or High (non-clinical). Return exactly: Severity Level: [level]\nWhy: [2-3 empathetic sentences]\nImmediate Next Step: [one action]. Maximum 80 words.",
    "weekly-plan": "Create a realistic concise weekly study plan (maximum 150 words), prioritize academic tasks, include Monday-Friday blocks, breaks/rest, and time-management tips. Do not overload.",
    "advice": "Give practical empathetic guidance (maximum 150 words) in this structure: You're not alone — here's how to move forward: Validate feelings; Step 1 urgent action; Step 2 next priority; Step 3 support/resource; Step 4 self-care; short encouraging closing.",
    "resources": "Suggest relevant support resources in general terms. Include university counselling/student support, campus security, peer support, and local emergency services where relevant. No unverified phone numbers or claims of official status. Explain how to locate verified local contacts.",
}

def reply(status, data):
    return {"statusCode": status, "headers": {"Content-Type":"application/json", "Access-Control-Allow-Origin": os.environ.get("CORS_ORIGIN", "*"), "Access-Control-Allow-Headers":"content-type", "Access-Control-Allow-Methods":"POST,OPTIONS"}, "body": json.dumps(data, ensure_ascii=False)}

def parse_body(event):
    body = event.get("body") or "{}"
    if event.get("isBase64Encoded"):
        import base64
        body = base64.b64decode(body).decode("utf-8")
    data = json.loads(body)
    if not isinstance(data, dict): raise ValueError("Request body must be a JSON object.")
    return data

def clean(value, label, limit=MAX_TEXT, required=False):
    if value is None: value = ""
    if not isinstance(value, str): raise ValueError(f"{label} must be text.")
    value = value.strip()
    if required and not value: raise ValueError(f"{label} is required.")
    if len(value) > limit: raise ValueError(f"{label} must be {limit} characters or fewer.")
    return value

def mock_answer(route, data):
    problem = data.get("problem", "")
    answers = {
      "severity": "Severity Level: Medium\nWhy: It sounds like several things are taking energy at once. Reaching out is a thoughtful first step, and the urgency could change depending on what support you have today.\nImmediate Next Step: Choose one trusted person or campus support service to contact today.",
      "weekly-plan": "Monday: List deadlines and do one 25-minute priority block. Tuesday: Two focused blocks with a 10-minute break. Wednesday: Review notes and ask for help on one sticking point. Thursday: Finish the nearest deadline, then stop at a set time. Friday: Light review and plan next week. Keep evenings for rest; adjust blocks around classes and energy.",
      "advice": "You're not alone — here's how to move forward:\nStep 1: Pick the smallest urgent task and spend ten minutes starting it.\nStep 2: Tell one trusted person what has been difficult.\nStep 3: Check your university's official student support or counselling service.\nStep 4: Take a short break, drink water, and give yourself room to reset.\nSmall steps count; you do not need to solve everything today.",
      "resources": "Start with your university's official student services or counselling office for confidential support options. Your student union or peer support group may also help you feel less alone. For an immediate safety concern, contact local emergency services or go to the nearest emergency department. Campus security contact details vary; check your university website or student handbook for verified numbers.",
    }
    return answers.get(route, "I'm here with you. It sounds like this has been a lot to carry. What feels most important to get through in the next hour? If you feel unsafe, please contact local emergency services or a trusted person now.")

def call_bedrock(route, data):
    problem = data.get("problem", "")
    context = "\n".join(x for x in [f"Student concern: {problem}" if problem else "", f"Academic context: {data.get('academic','')}" if data.get("academic") else "", f"Personal context: {data.get('context','')}" if data.get("context") else ""])
    if route == "chat":
        history = data.get("history", [])
        if not isinstance(history, list) or len(history) > MAX_HISTORY: raise ValueError("Chat history must contain at most 12 messages.")
        messages = []
        for item in history:
            if not isinstance(item, dict) or item.get("role") not in ("user", "assistant"): raise ValueError("Invalid chat history.")
            messages.append({"role": "user" if item["role"] == "user" else "assistant", "content": [{"text": clean(item.get("content"), "Chat message", 2000, True)}]})
        last = clean(data.get("message"), "Message", 2000, True)
        context = (context + "\n" if context else "") + "Latest student message: " + last
        messages.append({"role":"user", "content":[{"text":context}]})
        prompt = SYSTEM
    else:
        messages = [{"role":"user", "content":[{"text":PROMPTS[route] + "\n\n" + context}]}]
        prompt = SYSTEM
    client = boto3.client("bedrock-runtime", region_name=os.environ.get("BEDROCK_REGION") or os.environ.get("AWS_REGION") or os.environ.get("AWS_DEFAULT_REGION"), config=Config(connect_timeout=3, read_timeout=18, retries={"total_max_attempts":1}))
    result = client.converse(modelId=os.environ["BEDROCK_MODEL_ID"], system=[{"text":prompt}], messages=messages, inferenceConfig={"maxTokens":500, "temperature":0.4})
    text = "".join(part.get("text", "") for part in result["output"]["message"]["content"]).strip()
    if not text:
        raise BotoCoreError()
    return text

def handler(event, _context):
    if event.get("httpMethod") == "OPTIONS": return reply(200, {})
    route = (event.get("path") or "").rstrip("/").split("/")[-1]
    if route not in (*PROMPTS.keys(), "chat"): return reply(404, {"error":"Endpoint not found."})
    try:
        data = parse_body(event)
        data["problem"] = clean(data.get("problem"), "Problem", required=route != "chat")
        data["academic"] = clean(data.get("academic"), "Academic details", 2000)
        data["context"] = clean(data.get("context"), "Personal context", 2000)
        if route == "chat":
            data["message"] = clean(data.get("message"), "Message", 2000, True)
            history = data.get("history", [])
            if not isinstance(history, list) or len(history) > MAX_HISTORY: raise ValueError("Chat history must contain at most 12 messages.")
            cleaned_history = []
            for item in history:
                if not isinstance(item, dict) or item.get("role") not in ("user", "assistant"): raise ValueError("Invalid chat history.")
                cleaned_history.append({"role":item["role"], "content":clean(item.get("content"), "Chat message", 2000, True)})
            data["history"] = cleaned_history
            prior_user_context = " ".join(item["content"] for item in cleaned_history if item["role"] == "user")
            crisis_text = " ".join((data["problem"], data["academic"], data["context"], prior_user_context, data["message"]))
            if CRISIS.search(crisis_text): return reply(200, {"response":IMMEDIATE, "mock":False, "safety":True})
        elif CRISIS.search(" ".join((data["problem"], data["academic"], data["context"]))): return reply(200, {"response":IMMEDIATE, "level":"High", "mock":False, "safety":True})
        if os.environ.get("USE_MOCK", "false").lower() == "true":
            response = mock_answer(route, data)
            return reply(200, {"response":response, "mock":True})
        if not os.environ.get("BEDROCK_MODEL_ID", "").strip():
            return reply(503, {"error":"AI service is not configured. BEDROCK_MODEL_ID is required when demo mode is disabled."})
        return reply(200, {"response":call_bedrock(route, data), "mock":False, "provider":"amazon-bedrock"})
    except (ValueError, json.JSONDecodeError) as exc: return reply(400, {"error":str(exc)})
    except (ClientError, BotoCoreError):
        logger.exception("Bedrock request failed")
        return reply(502, {"error":"CampusCare could not reach its AI service. Please try again in a moment."})
    except Exception:
        logger.exception("Unexpected request error")
        return reply(500, {"error":"Something went wrong. Please try again."})
