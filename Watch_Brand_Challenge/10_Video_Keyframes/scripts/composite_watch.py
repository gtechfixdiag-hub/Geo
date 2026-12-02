"""Composite the ORIGINAL watch cutout onto an AI model plate.
Dial/case pixels are never regenerated: only scaled, colour-balanced, shadowed and clipped by the wrist."""
import numpy as np, cv2, sys, json
plate_p, cut_p, out_p, cfg = sys.argv[1], sys.argv[2], sys.argv[3], json.loads(sys.argv[4])
P = cv2.imread(plate_p).astype(np.float32)/255; H,W = P.shape[:2]
C = cv2.imread(cut_p, cv2.IMREAD_UNCHANGED).astype(np.float32)/255
# --- trim skin fringe from bracelet runs (measured bracelet x-extent) ---
for (ya,yb,xa,xb) in cfg.get('brace_clip',[]):
    C[ya:yb,:xa,3]=0; C[ya:yb,xb:,3]=0
# --- extend bracelet runs with foreshortened copies of the outermost real link row ---
def extend(C, row_a, row_b, n, up):
    strip = C[row_a:row_b]; pieces=[]
    for i in range(1,n+1):
        h = max(3, int((row_b-row_a)*(0.72**i)))
        pc = cv2.resize(strip,(strip.shape[1],h),interpolation=cv2.INTER_AREA).copy()
        pc[:,:,:3] *= 0.74**i
        pieces.append(pc)
    if up: return np.concatenate(pieces[::-1]+[C],0), sum(p.shape[0] for p in pieces)
    return np.concatenate([C]+pieces,0), 0
ta,tb = cfg['top_row']; ba,bb = cfg['bot_row']
C,_ = extend(C, ba, bb, cfg.get('ext_n',5), False)
C,off = extend(C, ta, tb, cfg.get('ext_n',5), True)
cfg['case_y']=[cfg['case_y'][0]+off, cfg['case_y'][1]+off]; cfg['dial_y']+=off
case_top, case_bot = cfg['case_y']            # case extent inside cutout (px)
s = cfg['case_h'] / (case_bot-case_top)
C = cv2.resize(C, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
ch, cw = C.shape[:2]; rgb, a = C[:,:,:3], C[:,:,3]
# colour balance: gentle white-balance shift toward plate key light
rgb = np.clip(rgb * np.array(cfg.get('wb',[1,1,1]))[::-1] * cfg.get('gain',1.0), 0, 1)
hs = cv2.cvtColor((rgb*255).astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32)
hs[:,:,1] *= cfg.get('sat',1.0); rgb = cv2.cvtColor(hs.clip(0,255).astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32)/255
cx, cy = cfg['center']                      # where the dial centre goes on the plate
dial_cy = (cfg['dial_y'])*s; x0 = int(cx - cw/2); y0 = int(cy - dial_cy)
# arm (skin) mask on plate: bright, warm pixels
hsv = cv2.cvtColor((P*255).astype(np.uint8), cv2.COLOR_BGR2HSV)
skin = ((hsv[:,:,2] > cfg.get('skin_v',35)) & (hsv[:,:,0] < 25) & (hsv[:,:,1] > 40)).astype(np.uint8)
skin = cv2.morphologyEx(skin, cv2.MORPH_CLOSE, np.ones((15,15),np.uint8))
skin = cv2.dilate(skin, np.ones((5,5),np.uint8)).astype(np.float32)
skin = cv2.GaussianBlur(skin,(9,9),3)
# full-size layers
L = np.zeros_like(P); A = np.zeros((H,W),np.float32); Z = np.zeros((H,W),np.float32)
def paste(dst, src):
    ys, xs = slice(max(0,y0), min(H,y0+ch)), slice(max(0,x0), min(W,x0+cw))
    dst[ys, xs] = src[ys.start-y0:ys.stop-y0, xs.start-x0:xs.stop-x0]
paste(L, rgb); paste(A, a)
caseband = np.zeros((ch,cw),np.float32); caseband[int(case_top*s):int(case_bot*s),:] = 1; paste(Z, caseband)
# bracelet wraps around wrist: visible only over the arm; darken toward the wrap edge
yy = np.arange(H)[:,None].astype(np.float32)
wrap = np.clip(1 - np.abs(yy-cy)/(cfg['wrist_half']), 0, 1)**0.6
brace_shade = 0.55 + 0.45*wrap
vis = Z + (1-Z)*skin
A2 = A*vis
L = L*(Z[:,:,None] + (1-Z[:,:,None])*brace_shade[:,:,None])
# contact + cast shadow
sh = cv2.GaussianBlur(A2, (0,0), cfg.get('shadow_blur',14))
M = np.float32([[1,0,cfg.get('shadow_dx',6)],[0,1,cfg.get('shadow_dy',16)]]); sh = cv2.warpAffine(sh, M, (W,H))
ao = cv2.GaussianBlur(A2,(0,0),4)
P2 = P*(1 - cfg.get('shadow_op',0.55)*sh[:,:,None])*(1-0.6*ao[:,:,None])
out = P2*(1-A2[:,:,None]) + L*A2[:,:,None]
cv2.imwrite(out_p, (np.clip(out,0,1)*255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95]); print(out_p)
