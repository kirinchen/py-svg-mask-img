# main_cairosvg_final.py
from PIL import Image
import cairosvg
import os
from io import BytesIO

# --- 參數設定區 ---
OUTLINE_COLOR = 'white'  # 外框線的顏色
OUTLINE_WIDTH = '1.0'  # 外框線的寬度
LINE_COLOR = 'black'  # 主線條的顏色
LINE_WIDTH = '0.4'  # 主線條的寬度


def create_puzzle_with_cairosvg(source_image_path, svg_mask_path, output_folder):
    try:
        source_img = Image.open(source_image_path).convert("RGBA")
    except FileNotFoundError as e:
        print(f"錯誤: 找不到來源圖片 - {e}")
        return

    try:
        with open(svg_mask_path, 'r', encoding='utf-8') as f:
            svg_content = f.read()
    except FileNotFoundError as e:
        print(f"錯誤: 找不到 SVG 檔案 - {e}")
        return

    # --- 1. 產生並渲染「白色外框」圖層 ---
    outline_svg = svg_content.replace('stroke="DarkBlue"', f'stroke="{OUTLINE_COLOR}"') \
        .replace('stroke="DarkRed"', f'stroke="{OUTLINE_COLOR}"') \
        .replace('stroke="Black"', f'stroke="{OUTLINE_COLOR}"') \
        .replace('stroke-width="0.1"', f'stroke-width="{OUTLINE_WIDTH}"')

    outline_png_data = cairosvg.svg2png(
        bytestring=outline_svg.encode('utf-8'),
        output_width=source_img.width,
        output_height=source_img.height
    )
    outline_layer = Image.open(BytesIO(outline_png_data))

    # --- 2. 產生並渲染「黑色主線」圖層 ---
    line_svg = svg_content.replace('stroke="DarkBlue"', f'stroke="{LINE_COLOR}"') \
        .replace('stroke="DarkRed"', f'stroke="{LINE_COLOR}"') \
        .replace('stroke="Black"', f'stroke="{LINE_COLOR}"') \
        .replace('stroke-width="0.1"', f'stroke-width="{LINE_WIDTH}"')

    line_png_data = cairosvg.svg2png(
        bytestring=line_svg.encode('utf-8'),
        output_width=source_img.width,
        output_height=source_img.height
    )
    line_layer = Image.open(BytesIO(line_png_data))

    # --- 3. 依序疊加圖層 ---
    temp_image = Image.alpha_composite(source_img, outline_layer)
    question_page = Image.alpha_composite(temp_image, line_layer)

    # --- 4. 儲存檔案 ---
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    answer_path = os.path.join(output_folder, "answer_page.jpg")
    source_img.convert("RGB").save(answer_path, quality=95)

    question_path = os.path.join(output_folder, "question_page.jpg")
    question_page.convert("RGB").save(question_path, quality=95)

    print(f"✅ 成功生成帶有清晰外框線的檔案 (使用 cairosvg):")
    print(f"   - 答案頁: {answer_path}")
    print(f"   - 題目頁: {question_path}")


# --- 使用方法 ---
if __name__ == '__main__':
    WD_PATH = os.path.dirname(__file__) or '.'
    create_puzzle_with_cairosvg(
        os.path.join(WD_PATH, 'answer_page.jpg'),
        os.path.join(WD_PATH, 'jigsaw.svg'),
        os.path.join(WD_PATH, 'output_puzzle_cairo')
    )