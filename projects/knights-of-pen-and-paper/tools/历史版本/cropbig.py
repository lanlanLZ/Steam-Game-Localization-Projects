from PIL import Image
img=Image.open("old_interface_exact.png").convert('RGBA')
img.crop((900,80,1500,680)).resize((1200,1200),Image.NEAREST).save("cjk_zoom.png")
img.crop((1200,3000,1800,3600)).resize((1200,1200),Image.NEAREST).save("latin_zoom.png")
print("ok")
