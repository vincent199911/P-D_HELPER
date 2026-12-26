"""A tiny colour fingerprint of every monster icon, used to recognise icons in pictures."""
import cv2,numpy as np
GX,GY=10,8; X0,X1,Y0,Y1=.12,.88,.10,.76
def cells(img,gx,gy):  # area mean over the inner region
    h,w=img.shape[:2]; a=img[int(round(Y0*h)):int(round(Y1*h)),int(round(X0*w)):int(round(X1*w))]
    return cv2.resize(a,(gx,gy),interpolation=cv2.INTER_AREA)
def ycc(b): 
    b=b.astype(np.float32); B,G,R=b[...,0],b[...,1],b[...,2]; y=.299*R+.587*G+.114*B
    return y,(B-y)*.564,(R-y)*.713
FX_,FY_=20,16
def fp(bgra):
    al=bgra[...,3:4].astype(np.float32)/255; pre=bgra[...,:3]*al
    def m(gx,gy):
        a=cells(al,gx,gy).reshape(gy,gx); c=cells(pre,gx,gy)/np.maximum(a,.02)[...,None]; return a,c
    a,c=m(FX_,FY_); y,_,_=ycc(c); a2,c2=m(5,4); _,cb,cr=ycc(c2)
    g=(y.ravel()/17).round().clip(0,15).astype(np.uint8); g=g[::2]<<4|g[1::2]
    q=np.concatenate([cb.ravel()+128,cr.ravel()+128]).clip(0,255).round().astype(np.uint8)
    return np.concatenate([g,q,np.packbits(a.ravel()>.75)])   # 160 + 40 + 40 bytes
def icon(sheet,k): x,y=(k%10)*102,(k//10)*102; return sheet[y:y+100,x:x+100]
