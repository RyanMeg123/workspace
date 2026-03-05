from pptx import Presentation
from pptx.util import Inches
import os

# 创建演示文稿
prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

# 图片路径
images = [
    "/Users/zwj/.openclaw/media/inbound/file_0---74dafb36-5392-4304-9ba7-ddb73eacb75f.jpg",
    "/Users/zwj/.openclaw/media/inbound/file_1---9d424a7f-9179-47ef-9caa-f5934a0d6fca.jpg",
    "/Users/zwj/.openclaw/media/inbound/file_2---62c64f15-aa47-46d6-9e89-f84f4e90f396.jpg",
    "/Users/zwj/.openclaw/media/inbound/file_3---dc4a0502-bd90-4301-b386-11bf21182f85.jpg",
    "/Users/zwj/.openclaw/media/inbound/file_4---2f92d0ee-f369-4644-a71a-8d4d49a2d9e7.jpg",
    "/Users/zwj/.openclaw/media/inbound/file_5---c3b884cc-c62e-4450-8135-f39c98896d85.jpg",
    "/Users/zwj/.openclaw/media/inbound/file_6---3d324374-1a25-4466-af78-e6038758ac54.jpg",
    "/Users/zwj/.openclaw/media/inbound/file_7---70567b02-18a7-4c7c-a02f-fb43a5dd1960.jpg",
    "/Users/zwj/.openclaw/media/inbound/file_8---8d420917-e21b-481f-aef5-0a83275e1a19.jpg",
    "/Users/zwj/.openclaw/media/inbound/file_9---c3e36000-cdf4-4199-b271-cbf4b2e09916.jpg"
]

# 为每张图片创建幻灯片
for i, img_path in enumerate(images):
    slide_layout = prs.slide_layouts[6]  # 空白布局
    slide = prs.slides.add_slide(slide_layout)
    
    # 添加图片填满整个幻灯片
    slide.shapes.add_picture(img_path, 0, 0, width=prs.slide_width, height=prs.slide_height)
    print(f"第 {i+1} 页已添加")

# 保存
output_path = "/Users/zwj/.openclaw/workspace/AI产品经理.pptx"
prs.save(output_path)
print(f"PPT 已保存: {output_path}")
