from PIL import Image, ImageDraw, ImageFont
from datetime import date,timedelta
import math
from pathlib import Path
P=Path(__file__).parent
import argparse, json, os, urllib.request
from datetime import datetime, timezone, time

def fetch_calendar(login, token, start, end):
    # GitHub GraphQL supplies actual daily counts and intensity levels.
    query = """query($login:String!, $from:DateTime!, $to:DateTime!) {
      user(login:$login) {
        contributionsCollection(from:$from,to:$to) {
          contributionCalendar { weeks { contributionDays { date contributionCount contributionLevel } } }
        }
      }
    }"""
    variables = {
        "login": login,
        "from": datetime.combine(start, time.min, tzinfo=timezone.utc).isoformat(),
        "to": min(datetime.now(timezone.utc), datetime.combine(end, time.max,tzinfo=timezone.utc)).isoformat(),
    }
    req = urllib.request.Request("https://api.github.com/graphql",
        data=json.dumps({"query":query,"variables":variables}).encode(),
        headers={"Authorization":f"Bearer {token}","Content-Type":"application/json","User-Agent":"Builder-Cube-Profile"})
    with urllib.request.urlopen(req,timeout=25) as res:
        payload=json.load(res)
    if payload.get("errors"):
        raise RuntimeError("GitHub contribution query failed: "+str(payload["errors"]))
    user=payload["data"]["user"]
    if not user:
        raise RuntimeError("GitHub account not found")
    levels={"NONE":0,"FIRST_QUARTILE":1,"SECOND_QUARTILE":2,"THIRD_QUARTILE":3,"FOURTH_QUARTILE":4}
    activity={}
    for w in user["contributionsCollection"]["contributionCalendar"]["weeks"]:
        for day in w["contributionDays"]:
            d=date.fromisoformat(day["date"])
            if start<=d<=end:
                activity[day["date"]]=[day["contributionCount"],levels[day["contributionLevel"]]]
    return activity

parser=argparse.ArgumentParser(description="Render 12 weeks of public GitHub contributions as animated building blocks.")
parser.add_argument("--user", default="JasperJorquia")
parser.add_argument("--output", type=Path, default=Path("assets/contributions"))
parser.add_argument("--snapshot", type=Path, help="Use a verified calendar snapshot instead of querying GitHub.")
args=parser.parse_args()
if args.snapshot:
    snapshot=json.loads(args.snapshot.read_text())
    end=date.fromisoformat(snapshot["end"])
    activity=snapshot["days"]
else:
    end=datetime.now(timezone.utc).date()
    token=os.environ.get("GITHUB_TOKEN")
    if not token:
        raise RuntimeError("GITHUB_TOKEN is required for the contribution query")
    activity=None
start=end-timedelta(days=(end.weekday()+1)%7+77)
if activity is None:
    activity=fetch_calendar(args.user,token,start,end)
# Every date must be present. Never silently label missing API data as zero.
expected=(end-start).days+1
if len(activity)!=expected:
    raise RuntimeError(f"Incomplete calendar: expected {expected} days, got {len(activity)}")
DAYS=[]
for k in range(expected):
    d=start+timedelta(days=k)
    n,l=activity[d.isoformat()]
    if not isinstance(n,int) or not isinstance(l,int) or n<0 or l not in range(5) or (n==0)!=(l==0):
        raise ValueError(f"Invalid contribution count or level for {d}")
    DAYS.append((d,k//7,k%7,n,l))
total=sum(d[3] for d in DAYS)
active_days=sum(d[3]>0 for d in DAYS)
args.output.mkdir(parents=True,exist_ok=True)
P=args.output
W,H=1060,382
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';BOLD='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf';MONO='/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
font=lambda p,s:ImageFont.truetype(p,s)
PALS={"dark":{"bg":"#101827","frame":"#354052","text":"#F0F3F7","muted":"#AEBACC","cell":"#1B2739","edge":"#2C3B50","colors":["#3B548A","#3765BD","#3975EE","#85ACFF"]},"light":{"bg":"#FAF9F6","frame":"#D8DCE3","text":"#18181B","muted":"#59616D","cell":"#EAEFF5","edge":"#D8DFE9","colors":["#BFCFF3","#7FA2EA","#3B73DD","#1D4ED8"]}}
origins=(458,77);sx=45;sy=38
active=sorted([d for d in DAYS if d[3]],key=lambda d:d[0]);index={d[0]:i for i,d in enumerate(active)}
def adjust(c,g):
 rgb=[int(c[i:i+2],16) for i in (1,3,5)];return tuple(max(0,min(255,round(a+(255-a)*g if g>0 else a*(1+g)))) for a in rgb)
def brick(draw,x,y,color,level):
 # One stud per active contribution day, with a small raised edge.
 draw.rounded_rectangle((x+1,y+5,x+33,y+30),radius=3,fill=adjust(color,-.48))
 draw.rounded_rectangle((x,y,x+32,y+26),radius=3,fill=color,outline=adjust(color,.21),width=1)
 draw.line((x+3,y+2,x+29,y+2),fill=adjust(color,.36),width=1)
 draw.ellipse((x+9,y+7,x+23,y+19),fill=adjust(color,-.31))
 draw.ellipse((x+9,y+5,x+23,y+17),fill=adjust(color,.22),outline=adjust(color,.4),width=1)
 draw.arc((x+10,y+6,x+22,y+16),195,340,fill=adjust(color,.52),width=1)
def render(theme,t):
 p=PALS[theme];im=Image.new('RGB',(W,H),p['bg']);d=ImageDraw.Draw(im)
 d.rectangle((0,0,W-1,H-1),outline=p['frame'],width=2)
 d.text((32,30),'CONTRIBUTIONS',font=font(MONO,19),fill=p['muted'])
 d.text((32,62),f'{total:,}',font=font(BOLD,82 if total<10000 else 62),fill=p['text'])
 d.text((32,165),'Public contributions',font=font(FONT,22),fill=p['text'])
 range_label=f'{start:%b} {start.day} – {end:%b} {end.day}, {end.year}' if start.year==end.year else f'{start:%b} {start.day}, {start.year} – {end:%b} {end.day}, {end.year}'
 d.text((32,201),range_label,font=font(FONT,17 if start.year==end.year else 15),fill=p['muted'])
 d.line((32,247,350,247),fill=p['frame'],width=1)
 d.text((32,267),f'{active_days} active day' + ('s' if active_days!=1 else ''),font=font(BOLD,20),fill=p['text'])
 d.text((32,302),'Last 12 weeks',font=font(FONT,18),fill=p['muted'])
 d.line((389,36,389,345),fill=p['frame'],width=1)
 # Label months at the first week in which they start, using data dates.
 last_month=None
 for col in range(12):
  week=start+timedelta(days=7*col)
  if week.month!=last_month:
   d.text((origins[0]+col*sx,42),week.strftime('%b'),font=font(FONT,17),fill=p['muted']);last_month=week.month
 for row,label in [(1,'Mon'),(3,'Wed'),(5,'Fri')]:d.text((407,origins[1]+row*sy+5),label,font=font(FONT,14),fill=p['muted'])
 for day,col,row,n,l in DAYS:
  x=origins[0]+col*sx;y=origins[1]+row*sy
  d.rounded_rectangle((x,y+3,x+32,y+29),radius=3,fill=p['cell'],outline=p['edge'],width=1)
 for day,col,row,n,l in active:
  delay=index[day]*(2.15/max(1,len(active)-1));progress=(t-delay)/.38
  if progress<0:continue
  q=min(1,progress);ease=1-(1-q)**3
  x=origins[0]+col*sx;y=origins[1]+row*sy-round(11*(1-ease))
  brick(d,x,y,p['colors'][l-1],l)
 d.text((origins[0],352),'Less',font=font(FONT,15),fill=p['muted'])
 for j,c in enumerate(p['colors']):
  d.rounded_rectangle((origins[0]+45+j*23,351,origins[0]+62+j*23,367), radius=2,fill=c)
 d.text((origins[0]+142,352),'More',font=font(FONT,15),fill=p['muted'])
 return im
for theme in ['dark','light']:
 still=render(theme,4);still.save(P/f'blocks-{theme}.png')
 frames=[render(theme,i/18) for i in range(54)]
 frames.append(still)
 frames[0].save(P/f'blocks-{theme}.gif',save_all=True,append_images=frames[1:],duration=[55]*(len(frames)-1)+[2500],optimize=True,disposal=1)
 print(theme, len(frames), (P/f'blocks-{theme}.gif').stat().st_size)
