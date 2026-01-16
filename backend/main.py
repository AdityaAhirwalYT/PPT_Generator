from fastapi import FastAPI, Form, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
import os
import uuid
import tempfile
import re
from pathlib import Path

# Add only spell checking import
try:
    from spellchecker import SpellChecker
    spell = SpellChecker()
    SPELL_CHECKER_AVAILABLE = True
except ImportError:
    SPELL_CHECKER_AVAILABLE = False

from models import PresentationRequest, PresentationResponse
from presentation_generator import UniversalPresentationGenerator
from utils import get_downloads_folder, get_available_templates, get_template_path, cleanup_temp_file
from config import DOWNLOADS_FOLDER

def fix_spelling_only(text):
    """Context-aware spell checker for universal text correction"""
    if not SPELL_CHECKER_AVAILABLE or not text.strip():
        return text
    
    # Remove question phrases only if at the very start
    question_patterns = r'^(what is|why is|how is|when is|where is|who is|which is|what are|why are|how are|tell me about|explain|describe)\b[\s:]?'
    processed_text = re.sub(question_patterns, '', text, flags=re.IGNORECASE).strip()
    
    # Context detection for better corrections
    is_technical = any(term in processed_text.lower() for term in 
                      ['health', 'medical', 'technology', 'data', 'analysis', 'science', 'research',
                       'system', 'algorithm', 'model', 'software', 'digital', 'computer'])

    # Common technical abbreviation patterns
    tech_patterns = {
        r'\bML\b': 'Machine Learning',
        r'\bAI\b': 'Artificial Intelligence', 
        r'\bIoT\b': 'Internet of Things',
        r'\bAPI\b': 'Application Programming Interface',
        r'\bNLP\b': 'Natural Language Processing',
        r'\bCV\b': 'Computer Vision',
        r'\bDL\b': 'Deep Learning',
        r'\bNN\b': 'Neural Network',
        r'\bUI\b': 'User Interface',
        r'\bUX\b': 'User Experience',
        r'\bIT\b': 'Information Technology',
        r'\bDB\b': 'Database',
        r'\bOS\b': 'Operating System'
    }
    
    # Apply technical expansions if technical context detected
    if is_technical:
        for pattern, replacement in tech_patterns.items():
            processed_text = re.sub(pattern, replacement, processed_text, flags=re.IGNORECASE)
    
    # Split into words for spell checking
    words = processed_text.split()
    corrected_words = []
    
    for word in words:
        # Clean word for checking (remove punctuation)
        clean_word = re.sub(r'[^\w]', '', word)
        
        # Skip words that are likely acronyms/abbreviations (short uppercase)
        if len(clean_word) <= 3 and clean_word.isupper():
            corrected_words.append(word)
        # Skip words that are already correct
        elif clean_word.lower() in spell:
            corrected_words.append(word)
        # Apply spell checking
        else:
            correction = spell.correction(clean_word.lower())
            if correction and correction != clean_word.lower():
                # Skip if correction is too different (likely wrong)
                if len(correction) > len(clean_word) + 3:
                    corrected_words.append(word)
                else:
                    # Preserve original punctuation and capitalization
                    if clean_word.isupper():
                        corrected_word = correction.upper()
                    elif clean_word.istitle():
                        corrected_word = correction.title()
                    else:
                        corrected_word = correction
                    
                    # Replace clean word with corrected word in original
                    final_word = word.replace(clean_word, corrected_word)
                    corrected_words.append(final_word)
            else:
                corrected_words.append(word)
    
    return " ".join(corrected_words)

# Create necessary directories
os.makedirs("templates", exist_ok=True)
os.makedirs("outputs", exist_ok=True)

app = FastAPI(
    title="Universal Presentation Generator API",
    description="AI-powered presentation generator backend",
    version="1.0.0"
)

# CORS middleware to allow frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/generate-presentation")
async def generate_presentation_with_popup(
    background_tasks: BackgroundTasks,
    template_number: int = Form(...),
    topic: str = Form(...),
    num_slides: int = Form(...)
):
    try:
        # Apply context-aware spell checking
        corrected_topic = fix_spelling_only(topic.strip())
        
        current_templates = get_available_templates()
        if not current_templates:
            raise HTTPException(status_code=404, detail="No template files found")
        
        if template_number not in current_templates:
            available_nums = list(current_templates.keys())
            raise HTTPException(status_code=400, detail=f"Template {template_number} not found. Available: {available_nums}")
        
        if num_slides < 3 or num_slides > 20:
            raise HTTPException(status_code=400, detail="Number of slides must be between 3 and 20")
        
        template_path = get_template_path(template_number)
        
        if not os.path.exists(template_path):
            raise HTTPException(status_code=404, detail=f"Template file not found: {template_path}")
        
        unique_id = str(uuid.uuid4())[:8]
        
        generator = UniversalPresentationGenerator()
        # Use corrected topic instead of original
        final_slides, professional_topic = generator.generate_presentation(corrected_topic, template_path, num_slides)
        
        safe_topic = re.sub(r"[^\w\s-]", "", professional_topic).strip()
        safe_topic = re.sub(r"[-\s]+", "_", safe_topic)[:50]
        output_filename = f"{safe_topic}_T{template_number}_{unique_id}.pptx"
        
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pptx") as temp_file:
            temp_path = temp_file.name
            
            from utils import analyze_template, remove_all_slides, find_layout, apply_formatting
            
            template_info, prs = analyze_template(template_path)
            if not template_info:
                raise HTTPException(status_code=500, detail="Failed to analyze template")
            
            remove_all_slides(prs)
            
            for slide_data in final_slides:
                layout = prs.slide_layouts[find_layout(template_info, slide_data["type"])]
                slide = prs.slides.add_slide(layout)
                apply_formatting(slide, slide_data)
            
            prs.save(temp_path)
            
            background_tasks.add_task(cleanup_temp_file, temp_path)
            
            return FileResponse(
                path=temp_path,
                media_type='application/vnd.openxmlformats-officedocument.presentationml.presentation',
                filename=output_filename
            )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating presentation: {str(e)}")

@app.get("/templates")
async def list_templates():
    current_templates = get_available_templates()
    return {
        "available_templates": current_templates,
        "count": len(current_templates)
    }

@app.get("/health")
async def health_check():
    current_templates = get_available_templates()
    return {
        "status": "healthy", 
        "downloads_folder": DOWNLOADS_FOLDER,
        "templates_detected": len(current_templates)
    }

@app.get("/")
async def root():
    return {
        "message": "Universal Presentation Generator API", 
        "status": "running",
        "version": "1.0.0",
        "endpoints": {
            "health": "/health",
            "templates": "/templates", 
            "docs": "/docs",
            "generate": "/generate-presentation"
        }
    }

if __name__ == "__main__":
    import uvicorn
    print(" Backend API Server Started!")
    print(" API Base URL: http://192.168.1.221:8002")
    print(f" Downloads: {DOWNLOADS_FOLDER}")
    print(" API Documentation:http://192.168.1.221:8002/docs")
    uvicorn.run(app, host="0.0.0.0", port=8002, reload=False)
