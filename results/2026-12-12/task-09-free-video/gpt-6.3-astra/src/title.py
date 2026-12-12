from PIL import Image,ImageDraw,ImageFont
im=Image.new('L',(2400,600))
p=ImageDraw.Draw(im)
f=ImageFont.truetype('/System/Library/Fonts/Supplemental/Didot.ttc',280)
for i,ch in enumerate("UMBRA"):
 p.text((1200+(i-2)*382,312),ch,font=f,fill=255,anchor='mm')
for i in [-1,1]:
 p.line((1200+30*i,498,1200+360*i,498),fill=155,width=2)
p.polygon([(1188,498),(1200,479),(1212,498),(1200,517)],fill=255)
open('src/title.raw','wb').write(im.tobytes())
