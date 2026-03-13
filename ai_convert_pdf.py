import requests
import base64
import json
from fpdf import FPDF
import os
import time
import sys
import io

OLLAMA_URL = "http://localhost:11434/api/generate"

# -----------------------------
# 圖片轉 base64
# -----------------------------
def encode_image(image_path):
    with open(image_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")
    

# Vision AI 分析圖片
# -----------------------------
def analyze_image(image_base64):

    prompt = """
請分析圖片並輸出JSON格式：

{
"關卡難度":"",
"挑戰級別":"",
"敵人名稱":"",
"難度積分":"",
"無BREAK獎勵":"",
"回合最大傷害":"",
"合計積分":"",
"最終積分":"",
"隊伍":[
{"角色":"","職業":""},
{"角色":"","職業":""},
{"角色":"","職業":""},
{"角色":"","職業":""},
{"角色":"","職業":""}
],
"MVP":""
}
"""

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": "qwen3-vl:8b",
            "prompt": prompt,
            "images": [image_base64],
            "stream": False
        }
    )

    result = response.json()["response"]

    try:
        data = json.loads(result)
    except:
        data = {"raw_text": result}

    return data

# 用 Gemma 生成分析報告
# -----------------------------
def generate_report(data):

    prompt = f"""
以下是遊戲結果數據：

{json.dumps(data, ensure_ascii=False, indent=2)}

請生成一份完整分析報告分別中文版本和英文版本，包含：

1. 關卡資訊
2. 積分分析
3. 隊伍配置
4. MVP分析
5. 最終結論

請條理清晰。
"""

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": "gemma3:12b",
            "prompt": prompt,
            "stream": False
        }
    )

    return response.json()["response"]

# 生成 PDF
# -----------------------------
def create_pdf(image_path, data, report, output_name):

    pdf = FPDF()
    pdf.add_page()
    # detective the chinese words
    pdf.add_font('Chinese', '', r'C:\Windows\Fonts\msjh.ttc', uni=True)
    pdf.set_font('Chinese', size=12)

    pdf.cell(0, 10, f"AI Game Analysis: {os.path.basename(image_path)}", ln=True)
    pdf.image(image_path, w=150)
    pdf.ln(10)
    # pdf.cell(0, 10, "AI Game Result Analysis", ln=True)

    # pdf.ln(5)

    # 插入圖片
    # pdf.image(image_path, w=180)

    # pdf.ln(10)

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

    # pdf.ln(5)

    # pdf.cell(0,10,"AI分析報告:",ln=True)

    # pdf.multi_cell(0,8,report)

    # pdf.output("analysis_test_report.pdf")


# -----------------------------
# 主程式
# -----------------------------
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
    # image_path =  os.path.join(base_path, "images", "test.jpg")
    # if not os.path.exists(image_path):
    #     print(f"錯誤：找不到檔案 {image_path}")
    #     return

    # image_base64 = encode_image(image_path)

    # print("AI 正在分析圖片...")

    # data = analyze_image(image_base64)

    # print("AI 正在生成報告...")

    # report = generate_report(data)

    # print("生成 PDF...")

    # create_pdf(image_path, data, report="")

    # print("完成 ✔  PDF 已生成")


if __name__ == "__main__":
    main()