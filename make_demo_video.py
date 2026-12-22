#!/usr/bin/env python3
"""Render SplitStage demo video (screen animation + subtitles, ~50s)."""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, DUR = 1280, 720, 30, 50
B = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
R = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
M = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
TX = "3596d2a6bd9e982652f16fc406935aef56a1d18a8f1145d880eacb925103ba64"
CREW = [("Director", 40), ("Writer", 30), ("Editor", 20), ("Actor", 10)]

def font(p, s): return ImageFont.truetype(p, s)
def center(d, y, text, f, fill):
    w = d.textlength(text, font=f); d.text(((W-w)/2, y), text, font=f, fill=fill)
def subtitle(d, text):
    d.rectangle([0, H-84, W, H], fill=(0,0,0))
    center(d, H-62, text, font(B, 34), (255,255,120))

def frame(t):
    img = Image.new("RGB", (W,H), (11,16,32)); d = ImageDraw.Draw(img)
    if t < 7:  # title / problem
        center(d, 170, "SplitStage", font(B, 96), (255,255,255))
        center(d, 300, "AI short-drama revenue splitting on Stellar", font(R, 40), (159,176,216))
        center(d, 400, "One merchant payment. Whole crew. One transaction.", font(R, 36), (220,228,255))
        subtitle(d, "Splitting crew pay by hand means disputes. SplitStage fixes it.")
    elif t < 16:  # shares
        center(d, 70, "Episode revenue: 100 XLM", font(B, 52), (255,255,255))
        p = min(1.0, (t-7)/5)
        for i,(role,pct) in enumerate(CREW):
            y = 190 + i*105
            d.text((180,y), role, font=font(B,38), fill=(255,255,255))
            d.rounded_rectangle([420,y+6,420+max(24,520*pct/40*p),y+44], 10, fill=(108,92,255))
            d.text((960,y), f"{pct}%  =  {pct*p:.0f} XLM", font=font(R,36), fill=(126,226,184))
        subtitle(d, "Agreed shares: director 40 / writer 30 / editor 20 / actor 10.")
    elif t < 27:  # terminal run
        d.rounded_rectangle([110,70,1170,600], 16, fill=(5,8,16), outline=(60,70,110), width=2)
        lines = ["$ python splitstage.py demo 100",
                 "Splitting 100 XLM to crew on Stellar testnet...",
                 "  director: 40.0000000 XLM",
                 "  writer:   30.0000000 XLM",
                 "  editor:   20.0000000 XLM",
                 "  actor:    10.0000000 XLM",
                 "TX HASH: " + TX[:32] + "...",
                 "Explorer: stellar.expert/explorer/testnet/tx/..."]
        n = min(len(lines), int((t-16)/1.2)+1)
        for i,line in enumerate(lines[:n]):
            d.text((150,120+i*56), line, font=font(M,30),
                   fill=(126,226,184) if i==0 else (220,228,255))
        subtitle(d, "Real run: 4 payment operations in a single transaction.")
    elif t < 38:  # receipt
        center(d, 110, "Confirmed on Stellar testnet", font(B, 56), (126,226,184))
        center(d, 220, "4 payments - atomic - memo: EP01 merchant placement split", font(R, 34), (220,228,255))
        d.rounded_rectangle([140,310,1140,470], 14, fill=(14,42,30), outline=(31,107,74), width=2)
        center(d, 340, "TX HASH", font(B, 30), (159,176,216))
        center(d, 390, TX[:44], font(M, 28), (255,255,255))
        center(d, 428, TX[44:], font(M, 28), (255,255,255))
        subtitle(d, "Everyone is paid at once - or nobody is. No screenshots needed.")
    else:  # verify + close
        center(d, 110, "Anyone can verify the receipt", font(B, 56), (255,255,255))
        center(d, 220, "stellar.expert/explorer/testnet/tx/" + TX[:24] + "...", font(M, 32), (126,226,184))
        for i,(role,pct) in enumerate(CREW):
            center(d, 320+i*52, f"{role}: {pct}.0000000 XLM  OK", font(R, 36), (220,228,255))
        center(d, 545, "SplitStage - try demo.html, run splitstage.py", font(B, 36), (255,255,255))
        subtitle(d, "SplitStage: crew pay, settled on-chain. Thank you!")
    return img

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "demo.mp4")
proc = subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24",
    "-s",f"{W}x{H}","-r",str(FPS),"-i","-","-an","-c:v","libx264","-pix_fmt","yuv420p",
    "-movflags","+faststart",out], stdin=subprocess.PIPE)
for i in range(FPS*DUR):
    proc.stdin.write(frame(i/FPS).tobytes())
proc.stdin.close(); proc.wait()
print(out, proc.returncode)
sys.exit(proc.returncode)
