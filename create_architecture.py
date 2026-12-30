
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

output = Path("assets/architecture.png")
output.parent.mkdir(exist_ok=True)

img = Image.new("RGB", (1400, 850), "#F4F7FB")
draw = ImageDraw.Draw(img)

font = ImageFont.truetype("arial.ttf", 25)
title_font = ImageFont.truetype("arial.ttf", 42)

draw.text((350, 35), "AI HEALTHCARE ASSISTANT", fill="#17365D",
          font=title_font)

boxes = [
    (450, 120, 950, 210, "USER INTERFACE - STREAMLIT"),
    (450, 280, 950, 370, "APPLICATION PROCESSING"),
    (100, 470, 400, 570, "HEALTHCARE CHATBOT"),
    (550, 470, 850, 570, "PDF SUMMARIZATION"),
    (1000, 470, 1300, 570, "HEALTHCARE ANALYTICS"),
    (450, 680, 950, 780, "KNOWLEDGE BASE & VECTOR DATABASE")
]

for x1, y1, x2, y2, label in boxes:
    draw.rounded_rectangle(
        (x1, y1, x2, y2), radius=18,
        fill="#DCEBFA", outline="#2563A6", width=4
    )
    draw.text((x1 + 20, y1 + 30), label, fill="#17365D",
              font=font)

def arrow(start, end):
    draw.line([start, end], fill="#2563A6", width=5)
    x, y = end
    draw.polygon([(x, y), (x-12, y-18), (x+12, y-18)],
                 fill="#2563A6")

arrow((700, 210), (700, 280))
arrow((700, 370), (250, 470))
arrow((700, 370), (700, 470))
arrow((700, 370), (1150, 470))
arrow((250, 570), (550, 680))
arrow((700, 570), (700, 680))

img.save(output)
print("Architecture diagram created successfully!")
