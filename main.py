import requests
import base64
import json
from fpdf import FPDF
import os
import time
import sys
import io
import config # 匯入設定檔

def load_file_content(file_path):
    """讀取外部檔案內容"""
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()
    
def encode_image(image_path):
    with open(image_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")
     
def analyze_image(image_base64):
    # 從外部讀取 Prompt
    prompt_content = load_file_content(config.PROMPT_VISION_PATH)
    
    response = requests.post(
        config.OLLAMA_URL,
        json={
            "model": config.MODEL_VISION,
            "prompt": prompt_content,
            "images": [image_base64],
            "stream": False
        }
    )
    result_text= response.json().get("response", "")
    try:
        return json.loads(result_text)
    except:
        return {"raw_data": result_text}

def generate_report(data):

    template = load_file_content(config.PROMPT_REPORT_PATH)
    
    full_prompt = f"{template}\n\n數據內容：\n{json.dumps(data, ensure_ascii=False)}"
    response = requests.post(
        config.OLLAMA_URL,
        json={
            "model": config.MODEL_REASONING,
            "prompt": full_prompt,
            "stream": False
        }
    )

    return response.json().get("response", "")

def create_pdf(image_path, data, report, output_name):

    pdf = FPDF()
    pdf.add_page()
    # detective the chinese words
    pdf.add_font('Chinese', '', r'C:\Windows\Fonts\msjh.ttc', uni=True)
    pdf.set_font('Chinese', size=12)

    pdf.cell(0, 10, f"AI Game Analysis: {os.path.basename(image_path)}", ln=True)
    pdf.image(image_path, w=150)
    pdf.ln(10)
    pdf.cell(0, 10, "數據摘要:", ln=True)

    for key, value in data.items():

        if key == "隊伍":

            pdf.cell(0,10,"隊伍:",ln=True)

            for member in value:
                pdf.cell(0,8,f"{member.get('角色','')} - {member.get('職業','')}",ln=True)

        else:
            pdf.cell(0,8,f"{key}: {value}",ln=True)
    pdf.ln(10)
    pdf.cell(0, 10, "AI 深度分析報告:", ln=True)
    pdf.multi_cell(0, 8, report)
    
    pdf.output(output_name)
    
def main():
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    base_path = os.path.dirname(__file__)
    
    image_dir = os.path.join(base_path, "images")
    output_dir = os.path.join(base_path, "reports")
    
    # 如果沒有 reports 資料夾就建一個
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    # 1. 自動偵測資料夾內所有圖片
    valid_extensions = ('.jpg', '.jpeg', '.png')
    image_files = [f for f in os.listdir(image_dir) if f.lower().endswith(valid_extensions)]

    if not image_files:
        print("📭 資料夾內沒有圖片，請放入圖片後再執行。")
        return

    print(f"📂 偵測到 {len(image_files)} 張圖片，開始自動化處理流程...")

    for filename in image_files:
        full_path = os.path.join(image_dir, filename)
        # 設定輸出的檔名，例如 test.jpg -> report_test.pdf
        output_pdf = os.path.join(output_dir, f"report_{os.path.splitext(filename)[0]}.pdf")
        
        print(f"\n--- 正在處理: {filename} ---")
        
        try:
            # Step 1: Vision AI 提取數據 (Qwen3-VL)
            img_b64 = encode_image(full_path)
            data = analyze_image(img_b64)
            
            # Step 2: 語言模型生成報告 (Gemma3)
            # 你可以取消下面這行的註解來啟用第二個模型
            report = generate_report(data) 
            # report = "預覽模式：尚未啟用 Gemma 報告生成" 
            
            # Step 3: 生成 PDF
            create_pdf(full_path, data, report, output_pdf)
            print(f"✅ 完成！報告已存至: {output_pdf}")
            
        except Exception as e:
            print(f"❌ 處理 {filename} 時出錯: {e}")

    print("\n✨ 所有任務處理完畢！")
    
    
if __name__ == "__main__":
    main()