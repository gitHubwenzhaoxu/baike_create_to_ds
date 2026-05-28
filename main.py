import json
import time
from tqdm import tqdm
from openai import OpenAI

# ========== 1. 基本配置 ==========
API_KEY = "sk-ddef06f914af4e5a81561099b5b088b3"  # ← 替换成你的 DeepSeek key
MODEL = "deepseek-chat"
BASE_URL = "https://api.deepseek.com"

INPUT_FILE = "terms.txt"
OUTPUT_FILE_JSON = "output.json"
OUTPUT_FILE_EXCEL = "output.xlsx"

# 初始化客户端
client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

# ========== 2. Prompt 模板 ==========
def generate_prompt(term):
    return f"""
你是一名百科数据生成专家，请根据给定名词“{term}”生成百科式JSON数据，
要求字段格式如下：

{{
  "id": "unique_id",
  "title": "词条标题",
  "type": "person | facility",
  "aliases": ["别名1", "别名2"],
  "summary": "一句话简介",
  "description": "详细介绍文本",
  "properties": {
    "birth_date": "人物出生日期，可空",
    "death_date": "人物逝世日期，可空",
    "nationality": "国籍或地区，可空",
    "gender": "性别，可空",
    "occupation": ["职业列表，可空"],
    "location": "设施位置，可空",
    "capacity": "设施容量，可空",
    "built_year": "建成年份，可空"
  },
  "relations": [
    {
      "type": "关系类型",
      "target_id": "关联词条ID",
      "target_title": "关联词条名称"
    }
  ],
  "categories": ["分类标签列表"],
  "images": ["图片URL"],
  "external_links": ["外部链接"],
  "update_time": "2025-10-22T17:00:00Z"
}}

请直接返回符合 JSON 语法的结果，不要加解释或文字说明。
"""

# ========== 3. 调用 DeepSeek 生成 ==========
def generate_entry(term):
    prompt = generate_prompt(term)
    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
        )
        content = response.choices[0].message.content.strip()
        return json.loads(content)
    except Exception as e:
        print(f"⚠️ 生成 {term} 失败：{e}")
        return None

# ========== 4. 主程序 ==========
def main():
    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        terms = [line.strip() for line in f if line.strip()]

    results = []
    for term in tqdm(terms, desc="生成百科数据"):
        data = generate_entry(term)
        if data:
            results.append(data)
        time.sleep(1.5)  # 防止 API 限流

    # 保存 JSON 文件
    with open(OUTPUT_FILE_JSON, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print(f"✅ 已生成 {len(results)} 条数据，保存在 {OUTPUT_FILE_JSON}")

    # 保存 Excel 文件
    try:
        import pandas as pd
        df = pd.DataFrame(results)
        df.to_excel(OUTPUT_FILE_EXCEL, index=False)
        print(f"✅ Excel 文件已保存：{OUTPUT_FILE_EXCEL}")
    except ImportError:
        print("⚠️ 未安装 pandas，跳过 Excel 导出。")

if __name__ == "__main__":
    main()
