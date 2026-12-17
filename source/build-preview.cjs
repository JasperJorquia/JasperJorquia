// Creates a self-contained local HTML review from the actual README.md.
// Requires marked: npm install marked (only for rebuilding a preview, not the README).
const {readFileSync,writeFileSync}=require('fs');
const path=require('path');
const {marked}=require('marked');
const root=path.resolve(__dirname,'..');
const md=readFileSync(path.join(root,'README.md'),'utf8');
const outputPath=process.argv[2];
if(!outputPath) throw new Error('Supply the destination HTML file path.');
const data=(name)=>'data:image/'+(name.endsWith('.gif')?'gif':'png')+';base64,'+readFileSync(path.join(root,'assets',name)).toString('base64');
const picture=md.match(/<picture>[\s\S]*?<\/picture>/)[0];
let rendered=marked.parse(md,{gfm:true});
rendered=rendered.replace(picture, '<img id="bc-hero" class="bc-hero" alt="Jasper Jorquia — cobalt Builder Cube" src="'+data('hero-light.png')+'">');
rendered=rendered.replace(/\.\/assets\/(\w[\w-]*\.png)/g,(_,p)=>data(p));
const css=`
#builder-final{box-sizing:border-box;max-width:820px;margin:0 auto;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Arial,sans-serif;font-size:14px;}
#builder-final *{box-sizing:border-box;}
#builder-final .bc-toolbar{display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap;padding:0 0 10px;color:#57606a}
#builder-final .bc-toolbar span{font-weight:600;font-size:13px}
#builder-final .bc-controls{display:flex;gap:5px;flex-wrap:wrap}
#builder-final button{font:inherit;border:1px solid #d0d7de;background:#fff;color:#24292f;border-radius:5px;padding:8px 12px;cursor:pointer}
#builder-final button[aria-pressed="true"]{color:#fff;background:#1d4ed8;border-color:#1d4ed8;}
#builder-final button:focus-visible,#builder-final a:focus-visible{outline:2px solid #FACC15;outline-offset:2px;}
#builder-final .bc-content{--paper:#fff;--ink:#1f2328;--muted:#59636e;--link:#0969da;--border:#d0d7de;--row:#f6f8fa;background:var(--paper);color:var(--ink);border:1px solid var(--border);border-radius:6px;padding:clamp(14px,4vw,30px);line-height:1.5;font-size:15px;overflow-wrap:anywhere}
#builder-final .bc-content[data-theme="dark"]{--paper:#0d1117;--ink:#e6edf3;--muted:#9da7b3;--link:#58a6ff;--border:#30363d;--row:#161b22;}
#builder-final .bc-content p{margin:0 0 16px}
#builder-final .bc-hero{width:100%;height:auto;display:block;margin:0 0 18px;}
#builder-final .bc-content img{max-width:100%;vertical-align:middle;}
#builder-final .bc-content h2{font-size:23px;line-height:1.25;letter-spacing:-.02em;margin:24px 0 14px;padding-bottom:8px;border-bottom:1px solid var(--border);font-weight:600;color:inherit}
#builder-final .bc-content a{color:var(--link);text-decoration:none}
#builder-final .bc-content a:hover{text-decoration:underline}
#builder-final table{border-collapse:collapse;table-layout:auto;width:100%;margin:0 0 15px;color:inherit;line-height:1.45;font-size:14px;}
#builder-final tr:nth-child(2n){background:var(--row);}
#builder-final td{border:1px solid var(--border);padding:11px 12px;vertical-align:middle;}
#builder-final td:first-child{width:136px;min-width:82px;}
#builder-final td strong{font-size:16px}
#builder-final td em{color:var(--muted);font-size:12px;font-style:normal}
#builder-final ul{padding-left:1.4em;margin:0 0 16px}
#builder-final li+li{margin-top:6px;}
#builder-final hr{border:0;border-top:1px solid var(--border);margin:21px 0 16px;}
#builder-final .bc-content p:last-child{margin-bottom:0;font-size:13px}
@media (max-width:480px){#builder-final .bc-content{font-size:14px;padding:12px}#builder-final td{padding:8px}#builder-final td:first-child{width:89px;min-width:75px}#builder-final table{font-size:13px}#builder-final .bc-content h2{font-size:20px}}
@media(prefers-color-scheme:dark){#builder-final .bc-toolbar{color:#a9b4c2}#builder-final button{background:#161b22;color:#e6edf3;border-color:#30363d}}
`;
const script=`
(function(){
const root=document.getElementById('builder-final');
const content=root.querySelector('.bc-content');
const hero=root.querySelector('#bc-hero');
const buttons=[...root.querySelectorAll('[data-pick]')];
const heroAssets=${JSON.stringify({light:{still:data('hero-light.png'),animation:data('hero-light.gif')},dark:{still:data('hero-dark.png'),animation:data('hero-dark.gif')}})};
let current='light';
let replayTimer;
function setTheme(theme){clearTimeout(replayTimer);current=theme;content.dataset.theme=theme;hero.src=heroAssets[theme].still;buttons.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.pick===theme)));}
function replay(){clearTimeout(replayTimer);if(window.matchMedia('(prefers-reduced-motion: reduce)').matches){hero.src=heroAssets[current].still;return;}const animation=heroAssets[current].animation;hero.src=heroAssets[current].still; requestAnimationFrame(()=>{hero.src=animation;});replayTimer=setTimeout(()=>{hero.src=heroAssets[current].still;},3300);}
buttons.forEach(b=>b.addEventListener('click',()=>setTheme(b.dataset.pick)));
root.querySelector('#bc-replay').addEventListener('click',replay);
})();
`;
const fragment=`<div id="builder-final">
<div class="bc-toolbar"><span>README preview</span><div class="bc-controls"><button type="button" data-pick="light" aria-pressed="true">Light</button><button type="button" data-pick="dark" aria-pressed="false">Dark</button><button type="button" id="bc-replay">↻ Replay assembly</button></div></div>
<article class="bc-content" data-theme="light" aria-label="GitHub-profile README preview">
${rendered}
</article>
</div>
<style>${css}</style>
<script>${script}</script>`;
if(process.argv.includes('--fragment'))writeFileSync(outputPath,fragment);
else writeFileSync(outputPath,'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Jasper Jorquia · Builder Cube README</title><style>body{max-width:860px;margin:24px auto;padding:0 14px;background:#f6f8fa}@media(prefers-color-scheme:dark){body{background:#010409}}</style></head><body>'+fragment+'</body></html>');
