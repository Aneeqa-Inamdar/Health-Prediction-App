import os
import requests
from dotenv import load_dotenv

load_dotenv()

HF_API_TOKEN = os.getenv("HUGGINGFACE_API_TOKEN")

def get_prediction(glucose, haemoglobin, cholesterol):
    prompt = f"""<|system|>
You are a health analysis AI. Keep your response under 50 words. Provide:
1. Possible health risk
2. Short explanation
3. Recommendation
</s>
<|user|>
Analyze the following blood test results.
Glucose: {glucose}
Haemoglobin: {haemoglobin}
Cholesterol: {cholesterol}
</s>
<|assistant|>
"""
    try:
        if not HF_API_TOKEN:
            raise Exception("Hugging Face API Token not found")
        
        API_URL = "https://api-inference.huggingface.co/models/HuggingFaceH4/zephyr-7b-beta"
        headers = {"Authorization": f"Bearer {HF_API_TOKEN}"}
        
        payload = {
            "inputs": prompt,
            "parameters": {
                "max_new_tokens": 60,
                "return_full_text": False,
                "temperature": 0.2
            }
        }
        
        response = requests.post(API_URL, headers=headers, json=payload)
        
        if response.status_code == 200:
            result = response.json()
            return result[0]['generated_text'].strip()
        else:
            raise Exception(f"API Error: {response.status_code}")
    except Exception as e:
        risks = []
        if float(glucose) > 125:
            risks.append("Possible Diabetes Risk")
        if float(haemoglobin) < 12:
            risks.append("Possible Anemia Risk")
        if float(cholesterol) > 240:
            risks.append("Possible Cardiovascular Risk")
        
        if not risks:
            return "No immediate high-risk conditions identified based on basic thresholds. Recommendation: Maintain a healthy lifestyle."
        
        if len(risks) > 1:
            recommendation = "Recommend doctor consultation."
        else:
            recommendation = "Recommend doctor consultation."
            
        explanation = ", ".join(risks)
        return f"Health Risk: {explanation}. {recommendation}"
