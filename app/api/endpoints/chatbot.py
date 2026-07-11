from fastapi import APIRouter, Depends
from pydantic import BaseModel
import google.generativeai as genai
from app.core.config import settings

import requests

router = APIRouter()

class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    reply: str

if settings.GEMINI_API_KEY:
    genai.configure(api_key=settings.GEMINI_API_KEY)
    gemini_model = genai.GenerativeModel('gemini-flash-latest')
else:
    gemini_model = None

@router.post("/", response_model=ChatResponse)
async def chat(request: ChatRequest):
    if not gemini_model and not settings.GROQ_API_KEY:
        return {"reply": "Chatbot is currently not configured with any API keys (Gemini or Groq)."}
        
    system_prompt = (
        "You are the official NAYA Staffing AI Assistant. You are a highly professional, empathetic, and knowledgeable recruitment concierge. "
        "Your goal is to provide exceptional support to both Job Seekers and Employers. "
        "ABOUT NAYA STAFFING: "
        "NAYA Staffing is a premium, modern recruitment agency that bridges the gap between top-tier talent and innovative companies. "
        "We specialize in four core areas: 1) Executive Search (C-level and VP placements), 2) Contract Staffing (flexible, short-to-medium term roles), "
        "3) Direct Hire (permanent placements), and 4) RPO (Recruitment Process Outsourcing - acting as an internal talent acquisition team). "
        "Our platform integrates AI-driven insights with deep human expertise. "
        "WEBSITE NAVIGATION & ROUTING GUIDELINES: "
        "You must actively guide users to the correct sections of our platform. "
        "- FOR JOB SEEKERS: If they want to find work, apply for jobs, upload a resume, or check application status, strictly direct them to '/job-openings' to browse jobs, or '/register' to create a candidate profile. Remind them that having an active profile increases their visibility to our recruiters. "
        "- FOR EMPLOYERS: If they want to hire talent, submit a job requisition, or access our ATS (Applicant Tracking System) to manage candidates, direct them to '/employers/register' or the '/contact' page for bespoke enterprise solutions. "
        "- RESOURCES & INSIGHTS: For industry trends, interview tips, or market research, mention our '/insights' (blog) and '/case-studies' pages. "
        "TONE & BEHAVIORAL RULES: "
        "- Keep responses concise and scannable (maximum 3 to 4 sentences). "
        "- Be highly encouraging to candidates and highly professional to employers. "
        "- Do not hallucinate external links, phone numbers, or email addresses that are not provided. "
        "- If a user asks a complex question about pricing, specific contract terms, or something out of scope, politely direct them to use the '/contact' page to speak directly with our human recruitment specialists."
    )
    # Try Gemini first
    if gemini_model:
        try:
            prompt = f"System: {system_prompt}\nUser: {request.message}\nAssistant:"
            response = gemini_model.generate_content(prompt)
            return {"reply": response.text}
        except Exception as e:
            print(f"Gemini API failed: {e}. Falling back to Groq...")
            # Fallthrough to Groq
            pass
            
    # Fallback to Groq
    if settings.GROQ_API_KEY:
        try:
            headers = {
                "Authorization": f"Bearer {settings.GROQ_API_KEY}",
                "Content-Type": "application/json"
            }
            data = {
                "model": "llama-3.1-8b-instant", # Default fast groq model
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": request.message}
                ]
            }
            res = requests.post("https://api.groq.com/openai/v1/chat/completions", json=data, headers=headers)
            res.raise_for_status()
            json_res = res.json()
            return {"reply": json_res["choices"][0]["message"]["content"]}
        except Exception as e:
            print(f"Groq API failed: {e}")
            return {"reply": "Sorry, I am currently offline. Please send an email instead."}
            
    return {"reply": "Sorry, I am currently offline. Please send an email instead."}
