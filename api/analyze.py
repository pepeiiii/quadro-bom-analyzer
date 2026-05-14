"""Serverless function: analyze construction toy photo and return BOM + structure."""

import json
import os
from http.server import BaseHTTPRequestHandler
from openai import OpenAI

client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY", ""))

SYSTEM_PROMPT = """You are an expert at analyzing modular construction toys, especially Quadro (tube-and-connector system).

Quadro has these standardized parts:

## Tubes (管材)
- Tube 15cm
- Tube 25cm
- Tube 35cm
- Tube 75cm
- Tube 15cm 180° (4 holes)

## Connectors (连接件)
- Straight Connector (直通连接件)
- Corner Connector 90° (90°弯角连接件)
- T-Connector (T型连接件)
- Cross Connector (十字连接件)
- 5-Way Connector (5通连接件)
- 6-Way Connector (6通连接件)
- Double Tube Connector (双管连接件)
- Caster Connector (脚轮连接件)

## Panels (面板)
- Panel 40x40cm
- Panel 40x20cm
- Hole Panel 40x40cm (带孔面板)

## Screws (螺丝)
- Standard Screw (标准螺丝)

## Accessories (配件)
- Multi-Wheel (多功能轮)
- Caster (脚轮)
- Modular Slide (模块化滑梯)
- Curved Slide (弧形滑梯)

Given a photo of an assembled Quadro (or similar modular toy) product, analyze it carefully and output:

1. **Bill of Materials (BOM)**: List every part with:
   - part_name: the specific part name from the list above (or describe if not standard)
   - part_name_zh: Chinese name
   - category: tube / connector / panel / screw / accessory
   - color: observed color
   - quantity: your best count
   - confidence: high / medium / low

2. **Product Structure Tree**: A hierarchical breakdown of how the product is assembled, showing sub-assemblies and which parts they use.

IMPORTANT:
- Count carefully. For connectors, count every visible joint node.
- For tubes, estimate lengths by comparing to the known panel size (40cm).
- Hidden/occluded parts should be inferred logically from the structure.
- Always output valid JSON.

Output format:
{
  "product_name": "descriptive name",
  "product_name_zh": "中文名称",
  "total_parts": number,
  "bom": [
    {
      "part_name": "...",
      "part_name_zh": "...",
      "category": "...",
      "color": "...",
      "quantity": number,
      "confidence": "high|medium|low"
    }
  ],
  "structure": {
    "name": "Main Assembly",
    "name_zh": "总装配",
    "children": [
      {
        "name": "Sub-assembly name",
        "name_zh": "子装配中文名",
        "parts": [
          {"part_name": "...", "quantity": number}
        ],
        "children": []
      }
    ]
  },
  "notes": "any observations or caveats about the analysis"
}
"""


class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        try:
            content_length = int(self.headers.get("Content-Length", 0))
            body = json.loads(self.rfile.read(content_length))
            image_b64 = body.get("image", "")

            if not image_b64:
                self._send_json(400, {"error": "No image provided"})
                return

            if not os.environ.get("OPENAI_API_KEY"):
                self._send_json(500, {"error": "OPENAI_API_KEY not configured"})
                return

            response = client.chat.completions.create(
                model="gpt-4.1-mini",
                response_format={"type": "json_object"},
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": "Please analyze this construction toy photo. Identify all parts, count them, and create a product structure tree. Output in JSON.",
                            },
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{image_b64}",
                                    "detail": "high",
                                },
                            },
                        ],
                    },
                ],
                max_tokens=4096,
            )

            result = response.choices[0].message.content
            self._send_json(200, json.loads(result))

        except json.JSONDecodeError:
            self._send_json(400, {"error": "Invalid JSON in request body"})
        except Exception as e:
            self._send_json(500, {"error": str(e)})

    def do_OPTIONS(self):
        self.send_response(200)
        self._set_cors_headers()
        self.end_headers()

    def _send_json(self, status, data):
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self._set_cors_headers()
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False).encode("utf-8"))

    def _set_cors_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
