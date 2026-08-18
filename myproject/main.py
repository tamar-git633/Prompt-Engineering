import os
import re
import subprocess
from typing import Tuple
from dotenv import load_dotenv
import gradio as gr
import requests

# טעינת משתני סביבה
load_dotenv()

# אתחול Google
api_key = os.getenv("GOOGLE_API_KEY")
if api_key:
    print("DEBUG: GOOGLE_API_KEY loaded successfully.")
else:
    print("Warning: GOOGLE_API_KEY not found in .env file")

def _clean_response(text: str) -> str:
    text = text.strip()
    text = re.sub(r"^```[^\n]*\n", "", text)
    text = re.sub(r"\n```$", "", text)
    return text.strip()

def _fallback_command(text: str) -> str:
    text_lower = text.lower()
    if any(word in text_lower for word in ["list", "show", "הצג", "dir"]):
        return "dir"
    if any(word in text_lower for word in ["ip", "כתובת"]):
        return "ipconfig"
    if "גודל" in text_lower and ("לסדר" in text_lower or "מיין" in text_lower):
        return "dir /O:-S"
    return ""

def _call_google_api(prompt: str) -> str:
    headers = {'Content-Type': 'application/json'}
    payload = {
        "contents": [{
            "parts": [{
                "text": (
                    "You are a translator from natural language to Windows CMD commands. "
                    "Respond ONLY with the command text. No explanations, no markdown, no code blocks.\n\n"
                    f"User request: {prompt}"
                )
            }]
        }]
    }

    # רשימת מודלים לניסוי - אם אחד נכשל, הוא מנסה מיד את הבא בתור!
    models_to_try = [
        "gemini-2.5-flash",        # המודל המעודכן ביותר ל-2026
        "gemini-1.5-flash",        # מודל סטנדרטי
        "gemini-1.5-pro"           # מודל חזק יותר
    ]
    
    last_error = ""
    for model in models_to_try:
        # המבנה המדויק שגוגל דורשת ב-v1: הכנסת שם המודל ישירות בנתיב
        url = f"https://generativelanguage.googleapis.com/v1/models/{model}:generateContent?key={api_key}"
        
        try:
            response = requests.post(url, headers=headers, json=payload, verify=False, timeout=7)
            
            if response.status_code == 200:
                data = response.json()
                if 'candidates' in data and data['candidates']:
                    return data['candidates'][0]['content']['parts'][0]['text']
            else:
                last_error = f"מודל {model} החזיר סטטוס {response.status_code}"
                # אם זה 404, הלולאה תמשיך אוטומטית למודל הבא ברשימה
                if response.status_code == 404:
                    continue
        except Exception as e:
            last_error = f"שגיאה עם {model}: {e}"
            continue

    # אם כל המודלים נכשלו, נדפיס את השגיאה האחרונה לטרמינל
    print(f"--- שגיאת API סופית --- {last_error}")
    return ""

def natural_language_to_command(prompt: str) -> Tuple[str, str]:
    if not api_key:
        fallback = _fallback_command(prompt)
        return (fallback, "שימוש בגיבוי (AI לא זמין).") if fallback else ("", "מפתח API חסר.")

    try:
        response_text = _call_google_api(prompt)
        command = _clean_response(response_text)
        if command:
            return command, "בוצע באמצעות Gemini AI ✨"
    except Exception as exc:
        print(f"--- שגיאת תקשורת/חסימת אינטרנט ---\n{exc}\n----------------")

    fallback = _fallback_command(prompt)
    return (fallback, "שימוש בגיבוי מקומי.") if fallback else ("", "ה-AI לא הגיב.")

def chat_fn(user_message, history):
    if not user_message: return history, ""
    
    command, explanation = natural_language_to_command(user_message)
    bot_res = f"פקודה: `{command}`\n\n({explanation})" if command else explanation
    
    if history is None:
        history = []
        
    history.append({"role": "user", "content": user_message})
    history.append({"role": "assistant", "content": bot_res})
    return history, ""

def build_interface():
    with gr.Blocks() as demo:
        gr.Markdown("# Terminal AI Agent")
        chatbot = gr.Chatbot(height=400)
        user_input = gr.Textbox(placeholder="כתבי פקודה...")
        user_input.submit(chat_fn, [user_input, chatbot], [chatbot, user_input])
    return demo

if __name__ == "__main__":
    requests.packages.urllib3.disable_warnings()
    
    port = int(os.getenv("GRADIO_SERVER_PORT", "7866"))
    print(f"Launching Gradio on port {port}")
    build_interface().launch(server_port=port)