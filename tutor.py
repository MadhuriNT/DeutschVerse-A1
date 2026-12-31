"""Optional Gemini API tutor for DeutschVerse A1, using the Python standard library."""
import os
import json
import re
import urllib.request
import urllib.error

def ask(message, topic="A1", history=None):
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    model = os.environ.get("GEMINI_MODEL", "gemini-3.1-flash-lite").strip().removeprefix("models/")
    if not key:
        return None, "AI is not configured. Set GEMINI_API_KEY in your terminal before starting Streamlit."
    if not re.fullmatch(r"[A-Za-z0-9._-]+", model):
        return None, "Invalid GEMINI_MODEL. Use an available Gemini model ID."

    reading = topic == "A1 content generation"
    system = (
        "You are DeutschVerse's German A1 tutor. Use accurate, beginner-friendly German "
        "with English translations. Keep content appropriate for students. "
        "Do not ask for personal information or claim to be an official exam."
    )
    if reading:
        system += " Return only the JSON requested by the user, without surrounding prose."
    else:
        system += " Explain in simple English, include examples and a short practice task with a solution. Current topic: " + topic
    contents = [
        {"role": "model" if m["role"] == "assistant" else "user",
         "parts": [{"text": str(m["content"])[:2500]}]}
        for m in (history or [])[-8:] if m.get("role") in ("user", "assistant")
    ]
    contents.append({"role": "user", "parts": [{"text": str(message)[:4000]}]})
    generation = {"maxOutputTokens": 3500 if reading else 1200}
    if reading:
        generation["responseMimeType"] = "application/json"
    payload = json.dumps({"systemInstruction": {"parts": [{"text": system}]},
                          "contents": contents, "generationConfig": generation}).encode()
    url = "https://generativelanguage.googleapis.com/v1beta/models/" + model + ":generateContent"
    request = urllib.request.Request(
        url, data=payload,
        headers={"Content-Type": "application/json", "x-goog-api-key": key},
        method="POST")
    try:
        with urllib.request.urlopen(request, timeout=45) as response:
            data = json.load(response)
        candidates = data.get("candidates", [])
        if not candidates:
            return None, "Gemini did not return an answer. Try rephrasing your question."
        text = "\n".join(part["text"] for part in candidates[0].get("content", {}).get("parts", [])
                         if isinstance(part.get("text"), str) and not part.get("thought"))
        if not text.strip():
            return None, "Gemini returned no text. Please try again."
        return text, None
    except urllib.error.HTTPError as e:
        errors = {400: "Gemini could not process the request. Check your API key and model.",
                  401: "Gemini could not authenticate. Check your API key.",
                  403: "Gemini access was denied. Check API permissions and project eligibility.",
                  404: "Gemini model not found. Check the model ID in Google AI Studio.",
                  429: "Gemini quota or rate limit reached. Wait and try again; check free-tier usage.",
                  503: "Gemini is temporarily busy. Please try again later."}
        return None, errors.get(e.code, f"Gemini request failed (HTTP {e.code}). Try again later.")
    except (urllib.error.URLError, ValueError, TimeoutError, KeyError, TypeError):
        return None, "Gemini is unavailable. Check your internet connection and try again."

def generate_readings(mode):
    """Optional extended content generation; validated structurally, not linguistically."""
    prompt=(
        "Create 3 new independent German CEFR A1 "+mode+" reading passages in simple language. "
        "Return ONLY strict JSON with no markdown: [{\"title\":\"...\",\"de\":\"German text\","
        "\"en\":\"full English translation\",\"prompt\":\"English comprehension question\","
        "\"answer\":\"correct choice\",\"choices\":[\"correct choice\",\"wrong 1\",\"wrong 2\",\"wrong 3\"],"
        "\"explanation\":\"English explanation with relevant German detail\"}]. "
        "Use student-appropriate situations. If sentences, 1 sentence each; if paragraphs, 3–5 sentences; "
        "if stories, 5–8 short sentences; if dialogues, 4–6 brief lines. Exactly 3 objects and 4 distinct answer choices."
    )
    raw,error=ask(prompt,"A1 content generation")
    if error:return None,error
    try:
        text=raw.strip()
        if text.startswith("```"):text=text.split("\n",1)[1].rsplit("```",1)[0].strip()
        items=json.loads(text)
        if not isinstance(items,list) or len(items)!=3:raise ValueError()
        output=[]
        for item in items:
            fields=["title","de","en","prompt","answer","explanation"]
            if not all(isinstance(item.get(k),str) and 0<len(item[k])<2400 for k in fields):raise ValueError()
            choices=item.get("choices",[])
            if not isinstance(choices,list) or len(choices)!=4 or not all(isinstance(x,str) and 0<len(x)<180 for x in choices) or len(set(choices))!=4 or item["answer"] not in choices:raise ValueError()
            output.append({"title":item["title"],"de":item["de"],"en":item["en"],"questions":[{"prompt":item["prompt"],"answer":item["answer"],"choices":choices,"explanation":item["explanation"],"de":item["de"],"en":item["en"],"kind":"choice"}]})
        return output,None
    except (ValueError,KeyError,TypeError,AttributeError,IndexError):
        return None,"The AI response did not match the reading format. Try again or use offline content."
