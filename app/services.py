import os
import json
from typing import List
from exa_py import Exa
from openai import OpenAI
from dotenv import load_dotenv
from .models import Course

load_dotenv()

class CourseFinder:
    def __init__(self):
        exa_key = os.getenv("EXA_API_KEY")
        openai_key = os.getenv("OPENAI_API_KEY")
        
        if not exa_key or not openai_key:
            raise ValueError("Please set EXA_API_KEY and OPENAI_API_KEY in your .env file")
            
        self.exa = Exa(api_key=exa_key)
        self.openai = OpenAI(api_key=openai_key)

    def find_courses(self, topic: str) -> List[Course]:
        # 1. Search with Exa
        # We search specifically on Udemy
        print(f"Searching for courses on '{topic}'...")
        try:
            response = self.exa.search_and_contents(
                f"best udemy course for {topic}",
                use_autoprompt=True,
                num_results=5,
                include_domains=["udemy.com"],
                end_published_date = "2025-12-12T04:59:59.999Z",
                start_published_date = "2025-11-11T05:00:00.000Z",
                text = True,
                type = "auto",
                user_location = "PE"
            )
        except Exception as e:
            # Fallback for older SDK versions or API changes
            if "unexpected keyword argument" in str(e) or "Invalid option" in str(e):
                print("Retrying without autoprompt...")
                response = self.exa.search_and_contents(
                    f"best udemy course for {topic}",
                    type="neural",
                    num_results=5,
                    include_domains=["udemy.com"],
                    text=True
                )
            else:
                raise e

        results = response.results
        
        if not results:
            return []
        
        # 2. Process with OpenAI to extract structured info
        prompt_data = []
        for res in results:
            # We take a snippet of the text to avoid token limits, 
            # usually the beginning contains the meta info.
            text_content = res.text[:1500] if res.text else ""
            prompt_data.append({
                "id": res.id,
                "title": res.title,
                "url": res.url,
                "text_snippet": text_content
            })
            
        system_prompt = """
        You are an expert education assistant. 
        Your task is to analyze raw text from Udemy course pages and extract key details.
        
        For each course provided in the input JSON:
        1. Summarize the 'description' in 1-2 sentences (in Spanish).
        2. Identify the 'level' (e.g., Principiante, Intermedio, Avanzado, Todos los niveles).
        3. Identify the 'price' if available (e.g., "$12.99", "Free", or "Ver en web").
        
        Return a JSON object with a single key 'courses' containing a list of objects.
        Each object must have:
        - 'id': (matches input id)
        - 'description': (string)
        - 'level': (string)
        - 'price': (string)
        """
        
        try:
            completion = self.openai.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": json.dumps(prompt_data)}
                ],
                response_format={"type": "json_object"}
            )
            
            content = completion.choices[0].message.content
            extracted_data = json.loads(content)
            enriched_map = {item['id']: item for item in extracted_data.get('courses', [])}
            
            courses = []
            for res in results:
                details = enriched_map.get(res.id, {})
                courses.append(Course(
                    title=res.title or "Sin título",
                    url=res.url,
                    description=details.get('description', 'No description available'),
                    level=details.get('level', 'N/A'),
                    price=details.get('price', 'N/A'),
                    score=res.score
                ))
            return courses

        except Exception as e:
            print(f"Error processing with AI: {e}")
            # Fallback to raw results if AI fails
            return [
                Course(
                    title=res.title or "Sin título",
                    url=res.url,
                    description="Detalles no disponibles (Error AI)",
                    level="N/A",
                    price="N/A",
                    score=res.score
                ) for res in results
            ]
