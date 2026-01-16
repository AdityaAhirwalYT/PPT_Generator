import requests
import time
import re
from config import NVIDIA_API_KEY, NVIDIA_BASE_URL, NVIDIA_MODEL


class UniversalAgenticAISystem:
    def __init__(self):
        self.nvidia_api_key = NVIDIA_API_KEY
        self.nvidia_base_url = NVIDIA_BASE_URL
        self.nvidia_model = NVIDIA_MODEL
        
        try:
            if not self._test_nvidia_connection():
                raise Exception("NVIDIA API test failed")
        except Exception as e:
            raise Exception("NVIDIA API not available")
        
        self.topic_analysis_agent = UniversalTopicAnalysisAgent(self)
        self.content_generation_agent = UniversalContentGenerationAgent(self)
        self.quality_assurance_agent = UniversalQualityAssuranceAgent(self)
        self.professional_standards_agent = UniversalProfessionalStandardsAgent(self)
    
    def _test_nvidia_connection(self):
        try:
            headers = {
                "Authorization": f"Bearer {self.nvidia_api_key}",
                "Content-Type": "application/json"
            }
            payload = {
                "model": self.nvidia_model,
                "messages": [{"role": "user", "content": "Test"}],
                "max_tokens": 10,
                "temperature": 0.1
            }
            response = requests.post(self.nvidia_base_url, headers=headers, json=payload, timeout=10)
            return response.status_code == 200
        except:
            return False
    
    def call_llm(self, prompt, agent_name="GenericAgent"):
        try:
            time.sleep(0.2)
            headers = {
                "Authorization": f"Bearer {self.nvidia_api_key}",
                "Content-Type": "application/json"
            }
            payload = {
                "model": self.nvidia_model,
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 600,
                "temperature": 0.1,
                "top_p": 0.9,
                "stream": False
            }
            response = requests.post(self.nvidia_base_url, headers=headers, json=payload, timeout=30)
            
            if response.status_code == 200:
                result = response.json()
                content = result.get("choices", [{}])[0].get("message", {}).get("content", "").strip()
                if content:
                    return content
            return ""
        except:
            return ""


class UniversalTopicAnalysisAgent:
    def __init__(self, system):
        self.system = system
        self.name = "UniversalTopicAnalysisAgent"
    
    def analyze_and_extract_topic(self, user_input):
        # Pre-clean the input to remove question words
        cleaned_input = self._pre_clean_input(user_input)
        
        topic_prompt = f"""
Extract a professional presentation topic from: "{cleaned_input}"

CRITICAL RULES - NAME PRESERVATION:
- Preserve proper names EXACTLY as written (Narendra Modi, Ravi Crop, Einstein, etc.)
- Do NOT change or "correct" people's names
- Maximum 4 words
- Professional title case
- Remove question words like what, why, how, when, where, who

RESPOND WITH ONLY THE TOPIC TITLE (preserve names exactly):
"""
        
        professional_topic = self.system.call_llm(topic_prompt, self.name).strip()
        
        if professional_topic and len(professional_topic.split()) <= 5:
            professional_topic = re.sub(r'^["\']+|["\']+$', '', professional_topic)
            return professional_topic
        else:
            return self._enhanced_name_preserving_fallback(cleaned_input)
    
    def _pre_clean_input(self, text):
        """Pre-clean input to remove question patterns"""
        # Remove question phrases first
        question_patterns = [
            r'\bwhat is\b', r'\bwhy is\b', r'\bhow is\b', r'\bwhen is\b', 
            r'\bwhere is\b', r'\bwho is\b', r'\bwhich is\b',
            r'\bwhat are\b', r'\bwhy are\b', r'\bhow are\b',
            r'\btell me about\b', r'\bexplain\b', r'\bdescribe\b',
            r'\bgive me information about\b', r'\bi want to know about\b'
        ]
        
        cleaned_text = text
        for pattern in question_patterns:
            cleaned_text = re.sub(pattern, '', cleaned_text, flags=re.IGNORECASE)
        
        # Clean up extra spaces
        cleaned_text = re.sub(r'\s+', ' ', cleaned_text).strip()
        return cleaned_text
    
    def _enhanced_name_preserving_fallback(self, text):
        original_words = text.split()
        
        # Comprehensive stop words and question words
        stop_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with',
            'what', 'which', 'is', 'are', 'was', 'were', 'tell', 'me', 'about', 'how', 
            'why', 'when', 'where', 'who', 'does', 'do', 'did', 'can', 'could', 'would',
            'should', 'will', 'shall', 'may', 'might', 'be', 'being', 'been', 'have',
            'has', 'had', 'explain', 'describe', 'discuss', 'give', 'provide', 'show',
            'information', 'know'
        }
        
        important_words = []
        
        for word in original_words:
            # Clean punctuation but preserve the word structure
            clean_word = re.sub(r'[^a-zA-Z]', '', word)
            
            # Skip if word is too short or is a stop word
            if len(clean_word) <= 2 or clean_word.lower() in stop_words:
                continue
            
            # Preserve proper nouns (capitalized words) exactly
            if word[0].isupper():
                important_words.append(clean_word)
            else:
                important_words.append(clean_word.capitalize())
        
        # Build final topic
        if len(important_words) >= 2:
            return " ".join(important_words[:4])
        elif len(important_words) == 1:
            return important_words[0]
        
        return "General Topic"


class UniversalContentGenerationAgent:
    def __init__(self, system):
        self.system = system
        self.name = "UniversalContentGenerationAgent"
    
    def generate_comprehensive_content(self, topic, num_slides):
        content_slides_needed = max(1, num_slides - 1)
        
        content_types = {
            "introduction": "basic introduction and overview",
            "background": "background information and historical context", 
            "key_aspects": "main points, key features, or major achievements",
            "historical_context": "historical development and evolution over time",
            "significance": "importance, impact, and why it matters",
            "applications": "practical applications and real-world uses",
            "benefits": "advantages, positive impacts, and benefits",
            "challenges": "obstacles, difficulties, and challenges faced",
            "current_status": "current situation and present state",
            "future_prospects": "future outlook, trends, and possibilities",
            "global_impact": "worldwide influence and international significance",
            "details": "important details and specific information",
            "recent_developments": "latest updates and recent changes",
            "conclusion": "summary, conclusions, and final thoughts"
        }
        
        generated_content = {}
        
        for content_type, description in content_types.items():
            bullets = self._generate_universal_bullets(topic, description, content_type)
            generated_content[content_type] = bullets
        
        return self._build_expanded_slide_structure(topic, generated_content, content_slides_needed)
    
    def _generate_universal_bullets(self, topic, description, content_type):
        universal_prompt = f"""
You are an expert on "{topic}". Generate exactly 8 bullet points about {description}.

CRITICAL - NAME PRESERVATION:
- If {topic} contains people's names, preserve them EXACTLY
- Keep all proper names as they are

REQUIREMENTS:
- Each bullet: 4-8 words maximum
- Be factual and informative
- Professional presentation style

FORMAT (ONLY OUTPUT THE NUMBERED LIST):
1. [Bullet point about {topic}]
2. [Bullet point about {topic}]
3. [Bullet point about {topic}]
4. [Bullet point about {topic}]
5. [Bullet point about {topic}]
6. [Bullet point about {topic}]
7. [Bullet point about {topic}]
8. [Bullet point about {topic}]
"""
        
        response = self.system.call_llm(universal_prompt, f"{self.name}-{content_type}")
        
        if response:
            bullets = self._extract_clean_bullets(response)
            if bullets and len(bullets) >= 6:
                return bullets
        
        return self._get_universal_fallback_bullets(content_type)
    
    def _extract_clean_bullets(self, response_text):
        bullets = []
        lines = response_text.split("\n")
        
        for line in lines:
            line = line.strip()
            
            if any(phrase in line.lower() for phrase in [
                "here is", "this version", "bullet point:", "explanation", "here are"
            ]):
                continue
            
            if line and (line[0].isdigit() or line.startswith(("-", "•", "*"))):
                bullet = re.sub(r'^\d+\.\s*|^[-•*]\s*', '', line).strip()
                
                word_count = len(bullet.split())
                if 4 <= word_count <= 8 and not any(phrase in bullet.lower() for phrase in [
                    "here is", "this is", "version", "revised", "bullet", "point"
                ]):
                    bullets.append(bullet)
        
        return bullets[:8]
    
    def _get_universal_fallback_bullets(self, content_type):
        fallback_bullets = {
            "introduction": ["Professional Overview and Introduction", "Key Features and Characteristics", "Basic Concepts and Fundamentals", "Scope and Coverage Areas", "Primary Focus and Objectives", "Essential Background Knowledge"],
            "background": ["Historical Origins and Development", "Foundational Elements and Basis", "Contributing Factors and Influences", "Early Stages and Evolution", "Contextual Information and Setting", "Preliminary Understanding and Basics"],
            "key_aspects": ["Main Components and Elements", "Primary Features and Attributes", "Core Principles and Concepts", "Essential Characteristics and Traits", "Fundamental Aspects and Properties", "Key Dimensions and Factors"],
            "conclusion": ["Summary of Key Points", "Final Thoughts and Reflections", "Overall Assessment and Evaluation", "Concluding Remarks and Observations", "Future Outlook and Recommendations", "Important Takeaways and Insights"]
        }
        
        return fallback_bullets.get(content_type, [
            "Important Information and Details", "Key Facts and Insights", "Relevant Data and Analysis",
            "Significant Points and Aspects", "Essential Knowledge and Understanding", "Critical Information and Context"
        ])
    
    def _build_expanded_slide_structure(self, topic, content, num_slides):
        slide_templates = [
            {"type": "title_only", "title": topic, "subtitle": ""},
            {"type": "bullet", "title": "Introduction", "bullets": content.get("introduction", [])},
            {"type": "bullet", "title": "Background", "bullets": content.get("background", [])},
            {"type": "bullet", "title": "Key Aspects", "bullets": content.get("key_aspects", [])},
            {"type": "bullet", "title": "Historical Context", "bullets": content.get("historical_context", [])},
            {"type": "bullet", "title": "Significance", "bullets": content.get("significance", [])},
            {"type": "bullet", "title": "Applications", "bullets": content.get("applications", [])},
            {"type": "bullet", "title": "Benefits", "bullets": content.get("benefits", [])},
            {"type": "bullet", "title": "Challenges", "bullets": content.get("challenges", [])},
            {"type": "bullet", "title": "Current Status", "bullets": content.get("current_status", [])},
            {"type": "bullet", "title": "Future Prospects", "bullets": content.get("future_prospects", [])},
            {"type": "bullet", "title": "Global Impact", "bullets": content.get("global_impact", [])},
            {"type": "bullet", "title": "Important Details", "bullets": content.get("details", [])},
            {"type": "bullet", "title": "Recent Developments", "bullets": content.get("recent_developments", [])},
            {"type": "bullet", "title": "Conclusion", "bullets": content.get("conclusion", [])}
        ]
        
        if num_slides <= len(slide_templates):
            return slide_templates[:num_slides]
        else:
            selected_slides = [slide_templates[0]]
            content_templates = slide_templates[1:]
            
            for i in range(1, num_slides):
                template_index = (i - 1) % len(content_templates)
                slide = content_templates[template_index].copy()
                selected_slides.append(slide)
            
            return selected_slides


class UniversalQualityAssuranceAgent:
    def __init__(self, system):
        self.system = system
        self.name = "UniversalQualityAssuranceAgent"
    
    def validate_and_improve_content(self, slides_data, original_topic):
        from utils import intelligent_name_aware_correction
        
        improved_slides = []
        
        for slide in slides_data:
            slide_type = slide.get("type", "")
            
            if slide_type == "bullet":
                improved_bullets = self._clean_universal_bullets(slide.get("bullets", []))
                slide["bullets"] = improved_bullets
            
            slide["title"] = intelligent_name_aware_correction(slide.get("title", ""))
            improved_slides.append(slide)
        
        return improved_slides
    
    def _clean_universal_bullets(self, bullets):
        from utils import intelligent_name_aware_correction
        
        if not bullets:
            return [
                "Key Information and Overview", "Important Facts and Details", "Significant Aspects and Features",
                "Relevant Background Information", "Current Status and Developments", "Impact and Importance"
            ]
        
        cleaned_bullets = []
        for bullet in bullets:
            cleaned = bullet.strip()
            cleaned = re.sub(r'^["\']+|["\']+$', '', cleaned)
            
            if 4 <= len(cleaned.split()) <= 8:
                cleaned_bullets.append(intelligent_name_aware_correction(cleaned))
        
        while len(cleaned_bullets) < 6:
            cleaned_bullets.append("Important Information and Details")
        
        return cleaned_bullets[:8]


class UniversalProfessionalStandardsAgent:
    def __init__(self, system):
        self.system = system
        self.name = "UniversalProfessionalStandardsAgent"
    
    def apply_professional_standards(self, slides_data):
        professional_slides = []
        
        for slide in slides_data:
            slide["title"] = self._format_universal_title(slide.get("title", ""))
            professional_slides.append(slide)
        
        return professional_slides
    
    def _format_universal_title(self, title):
        if not title:
            return "Presentation Topic"
        
        words = title.split()
        formatted_words = []
        
        for i, word in enumerate(words):
            if word.lower() in ['and', 'in', 'of', 'for', 'the', 'a', 'an']:
                if i == 0 or word.lower() == 'in':
                    formatted_words.append(word.capitalize())
                else:
                    formatted_words.append(word.lower())
            else:
                if word.istitle():
                    formatted_words.append(word)
                else:
                    formatted_words.append(word.capitalize())
        
        return " ".join(formatted_words)
