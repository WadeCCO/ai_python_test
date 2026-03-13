AI-Powered Game Result Analytics Pipeline
This project demonstrates an end-to-end automation workflow that uses Vision-Language Models (VLM) to extract structured data from game screenshots and generate comprehensive PDF reports.


Overview:

1. Visual Perception: Uses qwen3-vl:8b to parse game result screens into structured JSON.

2. Logic Reasoning: Uses gemma3:12b to analyze the data and generate a detailed performance report.

3. Automated Reporting: Outputs a professionally formatted PDF with multi-language support.

Key Features:
Batch Processing: Automatically scans the /images directory and processes all files in one go.

Structured Data Extraction: Converts non-structured visual information into valid JSON format.

Multi-language Support (Unicode): Successfully handled character encoding challenges to support Traditional Chinese and English outputs in PDF generation.
Local LLM Deployment: Fully implemented using Ollama for privacy and local inference.
