import os

def get_downloads_folder():
    downloads_path = os.path.join(os.path.expanduser('~'), 'Downloads')
    os.makedirs(downloads_path, exist_ok=True)
    return downloads_path

DOWNLOADS_FOLDER = get_downloads_folder()

# NVIDIA API Configuration
NVIDIA_API_KEY = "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"
NVIDIA_BASE_URL = "https://integrate.api.nvidia.com/v1/chat/completions"
NVIDIA_MODEL = "meta/llama-3.1-8b-instruct"

# Template Configuration
TEMPLATE_NAMES = {
    1: "Business Template", 2: "Academic Template", 3: "Creative Template",
    4: "Professional Template", 5: "Modern Template", 6: "Corporate Template",
    7: "Educational Template", 8: "Tech Template", 9: "Medical Template",
    10: "Marketing Template"
}
