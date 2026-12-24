import sys
import numpy as np
from PIL import Image
R = sys.argv[1]
def L(n):
    return np.array(Image.open(f"{R}/l_{n}.png").convert("L")) < 128
edge = L("Edge_Cuts")
# board area: everything inside the outline (rows/columns between the edges)
ys, xs = np.where(edge)
inside = np.zeros_like(edge)
inside[ys.min():ys.max()+1, xs.min():xs.max()+1] = True
drill = L("drill")
def side(cu, mask, silk, mirror=False):
    img = np.zeros(edge.shape + (3,), np.uint8); img[:] = (235, 235, 235)
    img[inside] = (22, 92, 48)                 # laminate under solder mask
    img[inside & cu] = (40, 130, 70)           # copper under solder mask
    img[inside & mask & cu] = (212, 175, 55)   # exposed pads (gold-coloured)
    img[inside & mask & ~cu] = (190, 170, 120) # mask opening without copper
    img[inside & silk & ~mask] = (245, 245, 245)
    img[drill] = (30, 30, 30)
    img[edge] = (120, 120, 120)
    im = Image.fromarray(img)
    if mirror:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    return im.crop((xs.min()-15, ys.min()-15, xs.max()+16, ys.max()+16))
side(L("F_Cu"), L("F_Mask"), L("F_Silkscreen")).save(f"{R}/pcb_top.png")
side(L("B_Cu"), L("B_Mask"), L("B_Silkscreen"), mirror=True).save(f"{R}/pcb_bottom.png")
print("ok")
