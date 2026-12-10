"""SAM 3 garment segmentation on a Modal GPU.

Deploy:   uv run modal deploy app.py
The FashRobe worker POSTs {"image_b64": ..., "prompts": [...]} and gets back
[{"label", "score", "png_b64"}, ...], one entry per garment found.

Needs two Modal secrets:
- "huggingface": HF_TOKEN from a Hugging Face account that has accepted the
  facebook/sam3 licence on its model page.
Calls are protected by Modal proxy auth: create a proxy token in Modal and give
the worker "<token id>.<token secret>" as SEGMENTATION_TOKEN.
"""

import modal

MODEL_ID = "facebook/sam3"

image = (
    modal.Image.debian_slim(python_version="3.12")
    .pip_install("torch>=2.6", "transformers>=5.0", "accelerate", "pillow", "numpy", "fastapi[standard]")
    .env({"HF_HUB_CACHE": "/cache"})
    .add_local_python_source("garments")
)
cache = modal.Volume.from_name("fashrobe-hf-cache", create_if_missing=True)
app = modal.App("fashrobe-segmenter", image=image)


@app.cls(
    gpu="L4",
    volumes={"/cache": cache},
    secrets=[modal.Secret.from_name("huggingface")],
    scaledown_window=120,  # stay warm 2 minutes after the last scan
    timeout=120,
)
class Segmenter:
    @modal.enter()
    def load(self):
        import torch
        from transformers import Sam3Model, Sam3Processor

        self.torch = torch
        self.model = Sam3Model.from_pretrained(MODEL_ID, device_map="cuda", dtype=torch.bfloat16)
        self.processor = Sam3Processor.from_pretrained(MODEL_ID)

    @modal.fastapi_endpoint(method="POST", requires_proxy_auth=True)
    def segment(self, body: dict) -> list[dict]:
        import base64
        import io

        from PIL import Image, ImageOps

        from garments import PROMPTS, Detection, cutout, merge

        photo = ImageOps.exif_transpose(Image.open(io.BytesIO(base64.b64decode(body["image_b64"])))).convert("RGB")
        prompts = [p for p in body.get("prompts", PROMPTS) if p in PROMPTS] or list(PROMPTS)

        torch, model, processor = self.torch, self.model, self.processor
        img_inputs = processor(images=photo, return_tensors="pt").to(model.device)
        sizes = img_inputs.get("original_sizes").tolist()
        with torch.no_grad():
            vision = model.get_vision_features(pixel_values=img_inputs.pixel_values.to(model.dtype))

        detections: list[Detection] = []
        for prompt in prompts:
            text_inputs = processor(text=prompt, return_tensors="pt").to(model.device)
            with torch.no_grad():
                outputs = model(vision_embeds=vision, **text_inputs)
            res = processor.post_process_instance_segmentation(
                outputs, threshold=0.5, mask_threshold=0.5, target_sizes=sizes
            )[0]
            for mask, box, score in zip(res["masks"], res["boxes"], res["scores"], strict=True):
                detections.append(
                    Detection(
                        label=PROMPTS[prompt],
                        score=float(score),
                        mask=mask.cpu().numpy().astype(bool),
                        box=tuple(int(v) for v in box.tolist()),
                    )
                )

        return [
            {"label": d.label, "score": round(d.score, 3), "png_b64": base64.b64encode(cutout(photo, d)).decode()}
            for d in merge(detections)
        ]
