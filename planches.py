import sys,glob,re
from PIL import Image,ImageDraw
d,out,w=sys.argv[1],sys.argv[2],int(sys.argv[3]);n=int(sys.argv[4]);S=sys.argv[5:]
f=[p for s in S for p in sorted(glob.glob(f'{d}/{s}-*/*.png'),key=lambda p:p[-9:])]
h=w*16//9;c=Image.new('RGB',(w*n,h*-(-len(f)//n)))
for i,p in enumerate(f):
    x=Image.open(p).convert('RGB').resize((w,h));ImageDraw.Draw(x).text((4,4),re.sub(r'\.png','',p.replace('\\','/').split('/')[-1]),fill='yellow');c.paste(x,(i%n*w,i//n*h))
c.save(out,quality=88);print(c.size)
