from agents import UniversalAgenticAISystem

class UniversalPresentationGenerator:
    def __init__(self):
        self.agentic_system = UniversalAgenticAISystem()
    
    def generate_presentation(self, user_topic, template_path, num_slides):
        professional_topic = self.agentic_system.topic_analysis_agent.analyze_and_extract_topic(user_topic)
        
        slides_content = self.agentic_system.content_generation_agent.generate_comprehensive_content(
            professional_topic, num_slides
        )
    
        improved_content = self.agentic_system.quality_assurance_agent.validate_and_improve_content(
            slides_content, user_topic
        )
    
        final_slides = self.agentic_system.professional_standards_agent.apply_professional_standards(
            improved_content
        )
        
        final_slides.append({"type": "thanks"})
        
        return final_slides, professional_topic
