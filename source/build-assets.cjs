/* Run from the repository root: node source/build-assets.cjs
   Requires Node.js with sharp and Python with Pillow. Poppins installed locally.
   Generates original geometry, then rasterizes the SVG (no network).
*/
const path = require('path');
const fs = require('fs');
const sharp = require('sharp');
const {spawnSync} = require('child_process');
const root = path.resolve(__dirname, '..');
const assets = path.join(root,'assets');
const cube = fs.readFileSync(path.join(__dirname,'cube-art.svg'),'utf8').trim().replace(/^<svg[^>]*>/,'').replace(/<\/svg>$/,'');
const settings = {
  light: {background:'#FAF9F6',ink:'#18181B',accent:'#1D4ED8',art:'#1D4ED8'},
  dark: {background:'#141C2B',ink:'#F0F3F7',accent:'#9EB9FF',art:'#9EB9FF'}
};
function hero(mode, frame) {
  const c=settings[mode];
  let drawing=cube;
  const layerOffsets=[[-27,24],[41,-6],[0,-25]];
  const delay=[0,0.13,0.29];
  if (frame!==null) {
    for (const [i,name] of ['base','middle','top'].entries()) {
      const time=Math.max(0,Math.min(1,(frame-delay[i])/(1-delay[i])));
      const progress=1-Math.pow(1-time,3);
      const x=layerOffsets[i][0]*(1-progress);
      const y=layerOffsets[i][1]*(1-progress);
      const opacity=0.20+0.80*Math.min(1,time*4);
      drawing=drawing.replace('class="jj-layer jj-'+name+'"','transform="translate('+x.toFixed(2)+' '+y.toFixed(2)+')" opacity="'+opacity.toFixed(3)+'"');
    }
  }
  return `<svg xmlns="http://www.w3.org/2000/svg" width="960" height="360" viewBox="0 0 960 360" role="img" aria-labelledby="title desc">
<title id="title">Jasper Jorquia — Builder Cube</title>
<desc id="desc">Cobalt and cream editorial banner with a modular cube made of three blue building-block layers and one yellow top piece.</desc>
<rect width="960" height="360" fill="${c.background}"/>
<rect width="960" height="7" fill="#1D4ED8"/>
<g font-family="Poppins, sans-serif" font-weight="700" fill="${c.ink}">
  <text x="55" y="151" font-size="102" letter-spacing="-5">Jasper</text>
  <text x="55" y="254" font-size="102" letter-spacing="-5">Jorquia<tspan fill="${c.accent}">.</tspan></text>
</g>
<g transform="translate(584 25) scale(1.05)" color="${c.art}">${drawing}</g>
<g transform="translate(59 290)"><rect width="40" height="7" fill="#1D4ED8"/><rect x="46" width="12" height="7" fill="#FACC15"/></g>
</svg>`;
}
(async()=>{
  const tmp=fs.mkdtempSync(path.join(require('os').tmpdir(),'builder-cube-'));
  try{
    for(const theme of ['light','dark']){
      const svg=hero(theme,null);
      fs.writeFileSync(path.join(assets,'hero-'+theme+'.svg'),svg);
      await sharp(Buffer.from(svg)).png().toFile(path.join(assets,'hero-'+theme+'.png'));
      const folder=path.join(tmp,theme);fs.mkdirSync(folder);
      const count=23;
      for(let i=0;i<count;i++){
        await sharp(Buffer.from(hero(theme,i/(count-1)))).png().toFile(path.join(folder,String(i).padStart(3,'0')+'.png'));
      }
      const cmd=spawnSync('python',[path.join(__dirname,'make-animation.py'),folder,path.join(assets,'hero-'+theme+'.png'),path.join(assets,'hero-'+theme+'.gif')],{stdio:'inherit'});
      if(cmd.status!==0)throw new Error('GIF render failed');
    }
    await sharp(path.join(assets,'logo.svg'),{density:192}).resize(256,256).png().toFile(path.join(assets,'logo.png'));
    for(const p of ['circlo','switchsync']) await sharp(path.join(assets,p+'.svg')).png().toFile(path.join(assets,p+'.png'));
  }finally{fs.rmSync(tmp,{recursive:true,force:true})}
})().catch(e=>{console.error(e);process.exit(1)});
