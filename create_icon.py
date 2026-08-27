from PIL import Image, ImageDraw

# 创建256x256的图标
img = Image.new('RGBA', (256, 256), (0, 0, 0, 0))
draw = ImageDraw.Draw(img)

# 绘制圆角矩形背景
draw.rounded_rectangle([20, 20, 236, 236], radius=50, fill=(52, 152, 219, 255))

# 绘制股票曲线
points = [(50, 150), (90, 120), (130, 140), (170, 80), (210, 100)]
draw.line(points, fill=(255, 255, 255, 255), width=8)

# 绘制箭头
draw.polygon([(200, 80), (210, 60), (220, 80)], fill=(255, 255, 255, 255))

# 保存为ico
img.save('icon.ico', format='ICO', sizes=[(16,16), (32,32), (48,48), (64,64), (128,128), (256,256)])
print("✅ 图标创建成功")