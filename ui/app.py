import os
import gradio as gr
import httpx

API_URL = os.getenv("API_URL", "http://localhost:8080")

async def get_installed_models():
    async with httpx.AsyncClient() as client:
        try:
            res = await client.get(f"{API_URL}/models")
            print(res)
            models = res.json()
            return gr.update(choices=models, value=models[0] if models else None)
        except Exception:
            return gr.update(choices=["qwen2.5-vl"], value="qwen2.5-vl")

async def process_image(img, model_name):
    if img is None: return "請上傳圖片"
    
    import tempfile
    import os as _os
    from PIL import Image
    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as tmp:
            tmp_path = tmp.name
        Image.fromarray(img).save(tmp_path)
        async with httpx.AsyncClient(timeout=120.0) as client:
            with open(tmp_path, "rb") as f:
                res = await client.post(
                    f"{API_URL}/analyze",
                    files={"file": f}
                )
        return res.json()["result"]
    finally:
        if tmp_path and _os.path.exists(tmp_path):
            _os.unlink(tmp_path)

with gr.Blocks() as demo:
    gr.Markdown("# 🥗 DietScan-VL (Ollama Native)")
    with gr.Row():
        with gr.Column():
            input_img = gr.Image(label="食物照片")
            model_selector = gr.Dropdown(choices=["qwen3-vl:4b"], label="目前載入的模型")
            btn = gr.Button("開始分析", variant="primary")
        with gr.Column():
            output_md = gr.Markdown(label="辨識結果")

    demo.load(get_installed_models, outputs=model_selector)
    btn.click(process_image, [input_img, model_selector], output_md)

if __name__ == "__main__":
    demo.launch(server_name="0.0.0.0", server_port=7860, theme=gr.themes.Soft())