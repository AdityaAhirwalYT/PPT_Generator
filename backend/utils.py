import json
import re
import textwrap
import os
from pathlib import Path
from typing import List, Dict, Any
from pptx import Presentation
from pptx.util import Pt
from pptx.enum.shapes import PP_PLACEHOLDER
from spellchecker import SpellChecker
from config import TEMPLATE_NAMES, get_downloads_folder

def intelligent_name_aware_correction(text):
    if not text or not isinstance(text, str):
        return str(text) if text else ""
    
    words = text.split()
    proper_names = []
    
    for word in words:
        clean_word = re.sub(r'[^a-zA-Z]', '', word)
        if (word.istitle() and len(clean_word) > 2 and 
            clean_word not in ['The', 'This', 'That', 'These', 'Those', 'And', 'But', 'Or', 'For', 'With', 'From']):
            proper_names.append(clean_word)
    
    if proper_names:
        return text
    
    try:
        spell = SpellChecker()
        corrected_words = []
        for word in words:
            clean_word = re.sub(r'[^a-zA-Z]', '', word).lower()
            if len(clean_word) > 2:
                corrected = spell.correction(clean_word)
                if corrected and corrected != clean_word:
                    if word.isupper():
                        corrected_words.append(corrected.upper())
                    elif word.istitle():
                        corrected_words.append(corrected.capitalize())
                    else:
                        corrected_words.append(corrected)
                else:
                    corrected_words.append(word)
            else:
                corrected_words.append(word)
        return " ".join(corrected_words)
    except:
        return text

def smart_text_wrap(text, width=60):
    if not text or not isinstance(text, str):
        return str(text) if text else ""
    
    if len(text) <= width or len(text.split()) <= 3:
        return text
    
    words = text.split()
    has_proper_names = any(word.istitle() and len(word) > 2 for word in words)
    
    if has_proper_names:
        return text if len(text) <= width * 1.5 else text
    
    text = re.sub(r"\s+", " ", text.strip())
    
    if len(text) > width:
        wrapped = textwrap.fill(text, width=width, break_long_words=False, break_on_hyphens=False)
        return wrapped
    
    return text

def get_available_templates():
    available_templates = {}
    for i in range(1, 11):
        template_path = os.path.join("templates", f"template{i}.pptx")
        if os.path.exists(template_path):
            available_templates[i] = {
                "name": TEMPLATE_NAMES.get(i, f"Template {i}"),
                "file": f"template{i}.pptx"
            }
    return available_templates

def get_template_path(template_number: int) -> str:
    current_templates = get_available_templates()
    if template_number in current_templates:
        return f"templates/{current_templates[template_number]['file']}"
    else:
        if current_templates:
            first_template = min(current_templates.keys())
            return f"templates/{current_templates[first_template]['file']}"
        else:
            return f"templates/template{template_number}.pptx"

def cleanup_temp_file(file_path: str):
    try:
        if os.path.exists(file_path):
            os.unlink(file_path)
    except:
        pass

def remove_all_slides(prs):
    for i in range(len(prs.slides) - 1, -1, -1):
        rId = prs.slides._sldIdLst[i].rId
        prs.part.drop_rel(rId)
        del prs.slides._sldIdLst[i]

def find_layout(template_info, slide_type):
    priorities = {
        "title_only": ["Title Slide", "Title Only", "Blank"],
        "bullet": ["Title and Content", "Title Only", "Blank"],
        "text_content": ["Title and Content", "Title Only", "Blank"],
        "thanks": ["Title Slide", "Title Only", "Blank"],
    }
    for pref in priorities.get(slide_type, ["Blank"]):
        for l in template_info["layouts"]:
            if pref.lower() in l["layout_name"].lower():
                return l["layout_index"]
    return {"title_only": 0, "bullet": 1, "text_content": 1, "thanks": 0}.get(slide_type, 1)

def _remove_subtitle_placeholders(slide):
    for shape in list(slide.shapes):
        try:
            if hasattr(shape, "placeholder_format"):
                ph_type = None
                try:
                    ph_type = shape.placeholder_format.type
                except:
                    ph_type = None
                if ph_type == PP_PLACEHOLDER.SUBTITLE:
                    sp = shape._element
                    sp.getparent().remove(sp)
        except:
            continue

def apply_formatting(slide, slide_data):
    t = slide_data["type"].lower()
    try:
        _remove_subtitle_placeholders(slide)

        if t == "title_only":
            title_set = False
            for shape in slide.shapes:
                if shape.has_text_frame and hasattr(shape, "placeholder_format"):
                    try:
                        ph_type = shape.placeholder_format.type
                    except:
                        ph_type = None
                    if ph_type == PP_PLACEHOLDER.TITLE or not title_set:
                        shape.text_frame.clear()
                        run = shape.text_frame.paragraphs[0].add_run()
                        corrected_title = intelligent_name_aware_correction(slide_data["title"])
                        run.text = corrected_title
                        run.font.size = Pt(36)
                        run.font.bold = True
                        title_set = True
                        break

        elif t == "bullet":
            ph = 0
            for shape in slide.shapes:
                if shape.has_text_frame and hasattr(shape, "placeholder_format"):
                    if ph == 0:
                        shape.text_frame.clear()
                        run = shape.text_frame.paragraphs[0].add_run()
                        corrected_title = intelligent_name_aware_correction(slide_data["title"])
                        run.text = smart_text_wrap(corrected_title, 60)
                        run.font.size = Pt(28)
                        run.font.bold = True
                    elif ph == 1:
                        shape.text_frame.clear()
                        bullets = slide_data.get("bullets", [])
                        
                        for i, bullet in enumerate(bullets):
                            clean_bullet = bullet.strip()
                            if any(phrase in clean_bullet.lower() for phrase in [
                                "here is", "this is", "revised bullet", "version", "bullet point:"
                            ]):
                                continue
                            
                            if i == 0:
                                p = shape.text_frame.paragraphs[0]
                            else:
                                p = shape.text_frame.add_paragraph()
                            
                            p.text = clean_bullet
                            p.level = 0
                            p.font.size = Pt(18)
                    ph += 1

        elif t == "thanks":
            msgs = ["Thank You", "Questions & Discussion"]
            sizes = [36, 24]
            ph = 0
            for shape in slide.shapes:
                if shape.has_text_frame and hasattr(shape, "placeholder_format") and ph < 2:
                    shape.text_frame.clear()
                    run = shape.text_frame.paragraphs[0].add_run()
                    run.text = msgs[ph]
                    run.font.size = Pt(sizes[ph])
                    run.font.bold = ph == 0
                    ph += 1
    except:
        pass

def analyze_template(template_path):
    try:
        prs = Presentation(template_path)
        return {"layouts": [{"layout_index": i, "layout_name": l.name} for i, l in enumerate(prs.slide_layouts)]}, prs
    except:
        return None, None
