# Gemini integration
"""
OpenRouter AI provider.
"""

from __future__ import annotations
import traceback

from openai import OpenAI

from config import (
    OPENROUTER_API_KEY,
    OPENROUTER_MODEL,
    OPENROUTER_URL,
)

from .base import AIBase


class OpenRouterAI(AIBase):
    """OpenRouter implementation."""

    def __init__(self):
        if not OPENROUTER_API_KEY:
            raise ValueError(
                "OPENROUTER_API_KEY not found in .env"
            )

        url = OPENROUTER_URL
        if "googleapis.com" in url and not url.endswith("/openai/") and not url.endswith("/openai"):
            url = "https://generativelanguage.googleapis.com/v1beta/openai/"

        self.client = OpenAI(
            api_key=OPENROUTER_API_KEY,
            base_url=url,
        )

    def generate(
        self,
        prompt: str | list,
        system_prompt: str = "",
    ) -> str:

        if isinstance(prompt, list):
            messages = prompt
        else:
            messages = []

            if system_prompt:
                messages.append(
                    {
                        "role": "system",
                        "content": system_prompt,
                    }
                )

            messages.append(
                {
                    "role": "user",
                    "content": prompt,
                }
            )

        try:
            import config
            
            # Direct Google Gemini REST API fallback to bypass OpenAI compatibility layer for native keys (e.g. AQ.)
            if "googleapis.com" in config.OPENROUTER_URL:
                try:
                    import urllib.request
                    import json
                    
                    # Extract clean model name (e.g. gemini-1.5-flash)
                    model_name = config.OPENROUTER_MODEL
                    if "/" in model_name:
                        parts = model_name.split("/")
                        model_name = parts[-1]
                        if model_name == "gemini-flash-1.5":
                            model_name = "gemini-1.5-flash"
                    
                    # Default model fallback for Google AI Studio
                    if not model_name.startswith("gemini-"):
                        model_name = "gemini-1.5-flash"

                    # Parse messages to Google's contents structure
                    contents = []
                    system_instruction_text = ""
                    
                    for msg in messages:
                        role = msg.get("role", "user")
                        content = msg.get("content", "")
                        
                        if role == "system":
                            system_instruction_text = content
                        else:
                            # Map assistant -> model
                            gemini_role = "model" if role == "assistant" else "user"
                            contents.append({
                                "role": gemini_role,
                                "parts": [{"text": content}]
                            })
                    
                    payload = {
                        "contents": contents,
                        "generationConfig": {
                            "temperature": 0.2
                        }
                    }
                    
                    if system_instruction_text:
                        payload["systemInstruction"] = {
                            "parts": [{"text": system_instruction_text}]
                        }
                    
                    api_key = config.OPENROUTER_API_KEY
                    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={api_key}"
                    
                    req = urllib.request.Request(
                        url,
                        data=json.dumps(payload).encode("utf-8"),
                        headers={"Content-Type": "application/json"},
                        method="POST"
                    )
                    
                    with urllib.request.urlopen(req, timeout=15) as response:
                        res_data = json.loads(response.read().decode("utf-8"))
                        candidates = res_data.get("candidates", [])
                        if not candidates:
                            raise ValueError(f"Gemini API returned no candidates: {res_data}")
                        
                        parts = candidates[0].get("content", {}).get("parts", [])
                        if not parts:
                            raise ValueError(f"Gemini API returned no parts: {res_data}")
                            
                        return parts[0].get("text", "").strip()
                except urllib.error.HTTPError as http_err:
                    try:
                        err_body = http_err.read().decode("utf-8")
                        err_json = json.loads(err_body)
                        msg = err_json.get("error", {}).get("message", http_err.reason)
                        print(f"Direct Gemini REST API HTTP Error {http_err.code}: {msg}")
                        return f"Gemini API Error {http_err.code}: {msg}"
                    except Exception:
                        return f"Gemini API HTTP Error {http_err.code}: {http_err.reason}"
                except Exception as gemini_err:
                    print(f"Direct Gemini REST API call failed: {gemini_err}")
                    traceback.print_exc()
                    return f"Gemini API Error: {gemini_err}"

            # Default OpenRouter/OpenAI-compatible client call
            if "openrouter.ai" in config.OPENROUTER_URL:
                try:
                    raw_response = self.client.chat.completions.with_raw_response.create(
                        model=config.OPENROUTER_MODEL,
                        messages=messages,
                        temperature=0.2,
                    )
                    response = raw_response.parse()
                    headers = raw_response.headers
                    
                    x_limit = headers.get("x-ratelimit-limit")
                    x_remaining = headers.get("x-ratelimit-remaining")
                    
                    if x_limit is not None:
                        config.OPENROUTER_LIMIT = int(x_limit)
                    if x_remaining is not None:
                        config.OPENROUTER_REMAINING = int(x_remaining)
                except Exception as raw_err:
                    print(f"Failed to fetch rate limits from headers: {raw_err}")
                    response = self.client.chat.completions.create(
                        model=config.OPENROUTER_MODEL,
                        messages=messages,
                        temperature=0.2,
                    )
            else:
                response = self.client.chat.completions.create(
                    model=config.OPENROUTER_MODEL,
                    messages=messages,
                    temperature=0.2,
                )

            if response is None:
                raise ValueError("OpenRouter API returned a null response.")
            if not getattr(response, "choices", None):
                raise ValueError("OpenRouter API response contains no choices.")
            if not response.choices[0] or not getattr(response.choices[0], "message", None):
                raise ValueError("OpenRouter API response choices structure is invalid.")
            
            content = response.choices[0].message.content
            if content is None:
                raise ValueError("OpenRouter API returned empty message content.")
                
            return content.strip()

        except Exception as e:
            traceback.print_exc()
            err_msg = str(e)
            if "429" in err_msg or "rate limit" in err_msg.lower() or "too many requests" in err_msg.lower():
                import config
                config.OPENROUTER_REMAINING = 0
            return str(e)