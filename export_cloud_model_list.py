"""
GitHub Actions定时执行脚本，海外服务器调用HF生成模型清单cloud_model_list.json
普通用户不要运行此脚本
"""
import json
from huggingface_hub import HfApi

OUTPUT_JSON = "cloud_model_list.json"
SEARCH_KEYWORD = "MiniMax Qwen MiniCPM DeepSeek GLM CogVideoX Wan"
LIMIT = 120

def log_cb(msg):
    print(f"[export] {msg}")

def main():
    api = HfApi()
    raw_list = []
    try:
        log_cb("开始调用HF API拉取模型列表")
        models = list(api.list_models(search=SEARCH_KEYWORD, sort="lastModified", limit=LIMIT))
        for m in models:
            if m.private:
                continue
            rid = m.modelId
            # 简易显存估算
            rid_low = rid.lower()
            if "h3‑gguf" in rid_low or "nvfp4" in rid_low or "int4" in rid_low:
                vram = 12
            elif "7b" in rid_low:
                vram =14
            elif "8b" in rid_low:
                vram =16
            elif "14b" in rid_low:
                vram =24
            else:
                vram =16
            item = {
                "repo": rid,
                "vram_need": vram,
                "note": f"☁️云端拉取 tags:{','.join(m.tags[:4])}",
                "group":"unknown",
                "disk_gb": round(vram*1.3,2)
            }
            raw_list.append(item)
        log_cb(f"成功获取 {len(raw_list)} 条模型")
    except Exception as e:
        log_cb(f"HF API异常 {str(e)}")

    payload = {
        "meta":{
            "generate_time":"auto",
            "keyword":SEARCH_KEYWORD,
            "count":len(raw_list)
        },
        "model_list":raw_list
    }
    with open(OUTPUT_JSON,"w",encoding="utf‑8") as f:
        json.dump(payload,f,ensure_ascii=False,indent=2)
    log_cb(f"已输出 {OUTPUT_JSON}")

if __name__ == "__main__":
    main()
