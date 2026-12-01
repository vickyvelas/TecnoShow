#!/usr/bin/env python3
"""Baja los videos de Drive de la planilla de reels, los comprime a 720p y los deja en public/videos.
Corre en GitHub Actions (tiene internet). Arma public/videos-drive.json = {driveId:{h:bool}}."""
import csv,io,json,os,re,subprocess,urllib.request
SHEET="1Q088s0KeJQPXdf_XSCd1sQgIFCPbnlx5i4Friuqn5ts"
ids=[]
def add(u):
    m=re.search(r'(?:id=|/d/)([\w-]{20,})',u or "")
    if m and m.group(1) not in ids: ids.append(m.group(1))
for u in open("scripts/reels/drive_ids.txt").read().split(): add("id="+u)
try:
    t=urllib.request.urlopen(f"https://docs.google.com/spreadsheets/d/{SHEET}/export?format=csv",timeout=60).read().decode()
    for row in csv.reader(io.StringIO(t)):
        for v in row: add(v)
except Exception as e: print("planilla:",e)
for e in json.load(open("public/reels.json")): add(e.get("video"))
os.makedirs("public/videos",exist_ok=True)
out=json.load(open("public/videos-drive.json")) if os.path.exists("public/videos-drive.json") else {}
for i in ids:
    mp4=f"public/videos/{i}.mp4"
    if i in out and os.path.exists(mp4): continue
    raw=f"/tmp/{i}.src"
    r=subprocess.run(["curl","-sL","--fail","-o",raw,f"https://drive.usercontent.google.com/download?id={i}&export=download&confirm=t"])
    if r.returncode or os.path.getsize(raw)<50000: print("no baja",i); continue
    pr=json.loads(subprocess.run(["ffprobe","-v","quiet","-print_format","json","-show_streams",raw],capture_output=True,text=True).stdout or "{}")
    vs=[s for s in pr.get("streams",[]) if s.get("codec_type")=="video"]
    if not vs: print("no es video",i); continue
    w,h=int(vs[0]["width"]),int(vs[0]["height"])
    rot=str(vs[0].get("tags",{}).get("rotate","0"))+json.dumps(vs[0].get("side_data_list",[]))
    if re.search(r'"rotation": -?90|^-?90',rot): w,h=h,w
    sc="scale=-2:'min(1280,ih)'" if w>=h else "scale='min(720,iw)':-2"
    r=subprocess.run(["ffmpeg","-y","-v","error","-i",raw,"-vf",sc,"-c:v","libx264","-preset","slow","-crf","28","-maxrate","3M","-bufsize","6M","-profile:v","high","-pix_fmt","yuv420p",
        "-c:a","aac","-b:a","96k","-t","90","-movflags","+faststart",mp4])
    if r.returncode: print("ffmpeg falló",i); continue
    subprocess.run(["ffmpeg","-y","-v","error","-ss","1","-i",mp4,"-frames:v","1","-vf","scale='min(480,iw)':-2","-q:v","4",f"public/videos/{i}.jpg"])
    out[i]={"h":w>h}; print("ok",i,w,h,os.path.getsize(mp4)//1024,"KB")
    os.remove(raw)
json.dump(out,open("public/videos-drive.json","w"),indent=0)
