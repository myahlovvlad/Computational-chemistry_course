'use strict';
const ids=['energy','sigma','concentration','length','stray'];
function model(p){
  for(const id of ids)if(!Number.isFinite(p[id]))throw Error('Неконечный параметр '+id);
  if(p.energy<2||p.energy>6||p.sigma<.03||p.sigma>.5||p.concentration<0||p.concentration>400||p.length<.1||p.length>2||p.stray<0||p.stray>.02)throw Error('Параметры вне области учебной модели');
  const ideal=10000*p.concentration*1e-6*p.length;
  return {kind:'simulation',parameters:p,wavelength_nm:1239.8419843320026/p.energy,
    FWHM_eV:2*Math.sqrt(2*Math.log(2))*p.sigma,ideal_A:ideal,
    observed_A:-Math.log10((10**(-ideal)+p.stray)/(1+p.stray)),
    limitations:'Independent Gaussian and concentration controls; no measured drug spectrum or calibrated epsilon'};
}
function current(){return model(Object.fromEntries(ids.map(id=>[id,Number(document.getElementById(id).value)])));}
function gaussianProfile(p,relative=false){
  const peak=1/(p.sigma*Math.sqrt(2*Math.PI)), ymax=relative?1:15, dx=8/500;
  const samples=Array.from({length:501},(_,i)=>{
    const e=i*dx,y=Math.exp(-.5*((e-p.energy)/p.sigma)**2)*peak;
    return {e,y};
  });
  const area=dx*samples.reduce((sum,p,i)=>sum+p.y*(i===0||i===500?.5:1),0);
  return {peak,ymax,area,samples,relative};
}
function render(){
  const result=current(),p=result.parameters,relative=document.getElementById('scale').value==='relative';
  const profile=gaussianProfile(p,relative), {peak,ymax,area,samples}=profile;
  const x=e=>75+e*(685/8), y=v=>250-v/ymax*210;
  const points=samples.map(s=>`${x(s.e)},${y(relative?s.y/peak:s.y)}`).join(' ');
  const yt=(relative?[0,.25,.5,.75,1]:[0,5,10,15]).map(v=>`<path d="M75 ${y(v)}H760" stroke="#d8e0e0"/><text x="65" y="${y(v)+4}" text-anchor="end" font-size="12">${v}</text>`).join('');
  const xt=Array.from({length:9},(_,i)=>`<text x="${x(i)}" y="270" text-anchor="middle" font-size="12">${i}</text>`).join('');
  // Numeric model values and fixed labels only enter SVG.
  document.getElementById('plot').innerHTML=`${yt}<path d="M75 40V250H760" stroke="#687777" fill="none"/><polyline points="${points}" fill="none" stroke="#087d78" stroke-width="3"/>${xt}<text x="350" y="290">Энергия / eV</text><text x="75" y="25">${relative?'Относительная высота I/Imax':'Плотность I(E), eV⁻¹ (фиксированная шкала)'}</text>`;
  document.getElementById('result').textContent=`E₀ ${p.energy.toFixed(2)} eV · λ₀ ${result.wavelength_nm.toFixed(2)} nm · FWHM ${result.FWHM_eV.toFixed(3)} eV · Высота ${peak.toFixed(3)} eV⁻¹ · Площадь 0–8 eV ≈ ${area.toFixed(6)} · c ${p.concentration} μmol/L · l ${p.length} cm · s ${p.stray} · A ideal ${result.ideal_A.toFixed(3)} · A observed ${result.observed_A.toFixed(3)}`;
}
ids.forEach(id=>document.getElementById(id).addEventListener('input',render));
document.getElementById('scale').addEventListener('change',render);
document.getElementById('export').addEventListener('click',()=>{
  const record={schema_version:1,id:crypto.randomUUID(),created_utc:new Date().toISOString(),lesson_id:'M08-L02',...current(),
    visualization_scale:document.getElementById('scale').value,gaussian_area_0_8:gaussianProfile(current().parameters).area,
    hypothesis:document.getElementById('hypothesis').value,decision:document.getElementById('decision').value,scientific_review:'NOT_RUN'};
  const url=URL.createObjectURL(new Blob([JSON.stringify(record,null,2)],{type:'application/json'}));
  const a=document.createElement('a');a.href=url;a.download=`spectral-evidence-${record.id}.json`;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
  document.getElementById('message').textContent='Создана новая версия. Сохраните файл в своём досье; аргумент требует оценки преподавателя.';
});
window.spectralModel={model,current,gaussianProfile};render();
