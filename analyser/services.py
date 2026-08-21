import ipaddress
import json
import re
from urllib.parse import urlparse
from django.conf import settings

SHORTENERS = {"bit.ly", "tinyurl.com", "t.co", "goo.gl", "ow.ly", "is.gd", "buff.ly", "cutt.ly", "rb.gy", "shorturl.at"}
SEVERITIES = {"low", "medium", "high", "critical"}

def risk_level(score):
    score = max(0, min(100, int(score)))
    return "low" if score < 25 else "moderate" if score < 50 else "high" if score < 75 else "critical"

def hostname_from_url(url):
    return (urlparse(url).hostname or "").lower()

def _excerpt(text, match, radius=65):
    start = max(0, match.start() - radius)
    end = min(len(text), match.end() + radius)
    value = text[start:end].strip()
    return ("…" if start else "") + value + ("…" if end < len(text) else "")

def _flag(title, severity, evidence, explanation, response):
    return {"title": title, "severity": severity, "evidence": evidence[:500], "explanation": explanation[:1000], "recommended_response": response[:1000]}

def demo_analyse(message="", url="", has_screenshot=False, category="other"):
    text = message.strip()
    flags, score = [], 5
    rules = [
        (r"(?:pay|send|deposit|fee|payment).{0,45}(?:₹|rs\.?|inr|\$|money|amount|today|now)|(?:₹|rs\.?|inr|\$)\s?\d+", 25, "Upfront payment request", "high", "The message appears to request money or a fee.", "Do not pay until you verify the sender through an official, independently found channel."),
        (r"\b(?:otp|one[- ]time password|pin|password|cvv|bank(?:ing)? details?)\b", 35, "Sensitive credential request", "critical", "Requests for OTPs, passwords, PINs or banking details can enable account theft.", "Do not share the requested information. Contact your bank or service using its official app or number."),
        (r"\b(?:urgent(?:ly)?|act now|immediately|last chance|within \d+ (?:minutes?|hours?)|today only)\b", 12, "Urgency or pressure", "medium", "Time pressure can discourage careful verification.", "Pause and verify independently before responding or taking action."),
        (r"(?:salary|earn|income).{0,25}(?:₹|rs\.?|inr|\$)\s?[1-9]\d{4,}|[1-9]\d{5,}.{0,20}(?:per month|monthly|salary)", 20, "Unusually high earnings claim", "high", "The compensation claim may be unrealistic without supporting details.", "Compare the role with the company’s official careers page and request a formal interview."),
        (r"\b(?:guaranteed|risk[- ]free|assured)\b.{0,35}\b(?:return|profit|double|income)\b|\bdouble your money\b", 35, "Guaranteed returns", "critical", "Guaranteed or risk-free investment returns are a strong risk indicator.", "Do not invest. Verify registration and claims with the relevant financial regulator."),
        (r"\b(?:bitcoin|btc|ethereum|eth|usdt|crypto(?:currency)?)\b.{0,40}\b(?:pay|send|transfer|wallet|deposit)\b", 30, "Cryptocurrency payment request", "high", "Cryptocurrency transfers are typically difficult to reverse.", "Do not transfer crypto until the recipient and purpose are independently verified."),
    ]
    for pattern, points, title, severity, explanation, response in rules:
        match = re.search(pattern, text, re.I | re.S)
        if match:
            score += points
            flags.append(_flag(title, severity, _excerpt(text, match), explanation, response))
    hostname = hostname_from_url(url) if url else ""
    if url:
        parsed = urlparse(url)
        if parsed.scheme == "http":
            score += 12
            flags.append(_flag("Unencrypted link", "medium", hostname, "The submitted link uses HTTP rather than HTTPS.", "Avoid entering information; find the organisation’s official website independently."))
        if hostname in SHORTENERS:
            score += 18
            flags.append(_flag("Shortened URL", "high", hostname, "Short links hide the final destination.", "Do not open the link; ask for the full official address."))
        try:
            ipaddress.ip_address(hostname)
            score += 22
            flags.append(_flag("Direct IP-address URL", "high", hostname, "Legitimate public services usually use a recognisable domain name.", "Do not visit it; locate the official website independently."))
        except ValueError:
            pass
        labels = hostname.split(".")
        if len(labels) >= 4 or any(x in labels[:-2] for x in ("login", "verify", "secure", "account", "payment")):
            score += 10
            flags.append(_flag("Suspicious subdomain pattern", "medium", hostname, "The hostname uses a complex or trust-seeking subdomain.", "Read the registrable domain carefully and navigate from the official website instead."))
    score = min(score, 100)
    level = risk_level(score)
    positives = []
    if text and not flags:
        positives.append("No common high-risk phrases were detected by the limited rule-based screen.")
    limitations = ["Demo Analysis Mode uses limited automated screening and cannot independently verify the sender, company or claims."]
    if has_screenshot:
        limitations.append("Screenshot contents were not analysed in demo mode. Paste the visible text for screening.")
    return {
        "risk_score": score, "risk_level": level, "confidence": "medium" if flags else "low",
        "summary": ("Potential risk indicators detected. Exercise caution and verify the request independently." if flags else "No strong indicators were found by this limited screen, but legitimacy could not be independently verified."),
        "red_flags": flags, "positive_signals": positives,
        "recommended_actions": ["Do not share passwords, OTPs, banking details or identity documents.", "Verify the sender using contact details you find independently.", "Pause before paying, clicking links or installing software."],
        "verification_questions": ["Can this request be confirmed through the organisation’s official website?", "Why is this action or payment required now?", "Can the sender provide verifiable company and contact details?"],
        "limitations": limitations,
    }

def validate_report(data):
    if not isinstance(data, dict):
        raise ValueError("The AI response was not a JSON object.")
    try:
        score = max(0, min(100, int(data.get("risk_score", 0))))
    except (TypeError, ValueError):
        score = 0
    confidence = str(data.get("confidence", "low")).lower()
    if confidence not in {"low", "medium", "high"}:
        confidence = "low"
    def strings(key, limit=12):
        value = data.get(key, [])
        return [str(x)[:1000] for x in value[:limit] if isinstance(x, (str, int, float))] if isinstance(value, list) else []
    flags = []
    for item in data.get("red_flags", [])[:12] if isinstance(data.get("red_flags"), list) else []:
        if not isinstance(item, dict): continue
        severity = str(item.get("severity", "medium")).lower()
        flags.append(_flag(str(item.get("title", "Risk indicator"))[:120], severity if severity in SEVERITIES else "medium", str(item.get("evidence", "")), str(item.get("explanation", "Potential risk indicator detected.")), str(item.get("recommended_response", "Verify independently before acting."))))
    return {"risk_score": score, "risk_level": risk_level(score), "confidence": confidence,
        "summary": str(data.get("summary", "Could not fully assess this submission."))[:1500], "red_flags": flags,
        "positive_signals": strings("positive_signals"), "recommended_actions": strings("recommended_actions"),
        "verification_questions": strings("verification_questions"), "limitations": strings("limitations")}

def gemini_analyse(message="", url="", image_bytes=None, image_mime=None, category="other"):
    from google import genai
    from google.genai import types
    client = genai.Client(api_key=settings.GEMINI_API_KEY, http_options=types.HttpOptions(timeout=30_000))
    prompt = f"""Analyse this potentially suspicious {category} communication. Return JSON only matching this schema:
{{"risk_score":0,"risk_level":"low","confidence":"medium","summary":"","red_flags":[{{"title":"","severity":"low","evidence":"","explanation":"","recommended_response":""}}],"positive_signals":[],"recommended_actions":[],"verification_questions":[],"limitations":[]}}
Use cautious language; never claim certainty. Evidence must be an exact excerpt from supplied content, never invented. Consider full context. URL (never visit it): {url or 'none'}\nMessage:\n{message or '[none supplied]'}"""
    contents = [prompt]
    if image_bytes:
        contents.append(types.Part.from_bytes(data=image_bytes, mime_type=image_mime))
    response = client.models.generate_content(model="gemini-2.5-flash", contents=contents,
        config=types.GenerateContentConfig(response_mime_type="application/json", temperature=0.1))
    try:
        return validate_report(json.loads(response.text))
    except (json.JSONDecodeError, TypeError) as exc:
        raise ValueError("The AI returned an invalid report. Please try again.") from exc

def analyse(message="", url="", screenshot=None, category="other"):
    if not settings.GEMINI_API_KEY:
        return demo_analyse(message, url, bool(screenshot), category), "demo"
    image_bytes = screenshot.read() if screenshot else None
    mime = getattr(screenshot, "content_type", None) if screenshot else None
    # Retry once because short-lived Gemini/network failures should not silently
    # turn a screenshot analysis into a low-risk demo result.
    for _attempt in range(2):
        try:
            return gemini_analyse(message, url, image_bytes, mime, category), "gemini"
        except Exception:
            # Do not log the exception: provider errors can contain request data.
            continue
    report = demo_analyse(message, url, bool(screenshot), category)
    report["limitations"].insert(0, "Gemini analysis was temporarily unavailable after two attempts. This report uses limited automated screening and is not an AI screenshot assessment.")
    return report, "demo"
