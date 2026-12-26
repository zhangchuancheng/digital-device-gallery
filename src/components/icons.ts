const paths:Record<string,string>={
  mark:'<path d="m12 1.7 10.1 5.7L12 13.2 1.9 7.4Z" fill="currentColor" stroke="none"/><path d="m2 11.9 10 5.7 10-5.7M2 16.3 12 22l10-5.7" stroke-width="2.1"/>',
  search:'<circle cx="10.25" cy="10.25" r="6.75"/><path d="m15.2 15.2 5.9 5.9"/>',
  sort:'<path d="M3 5h12M3 11h8M3 17h5m10-8v12l-3-3m3 3 3-3"/>',
  down:'<path d="m6 9 6 6 6-6"/>',
  left:'<path d="m14.5 5-7 7 7 7"/>',
  right:'<path d="m9.5 5 7 7-7 7"/>',
  back:'<path d="M20 12H3m7-7-7 7 7 7"/>',
  close:'<path d="M5.5 5.5l13 13m-13 0 13-13"/>',
  tick:'<path d="m4 12 5 5L20 6"/>',
  expand:'<path d="M4 14v6h6m4 0h6v-6M4 10V4h6m4 0h6v6"/>',
  collapse:'<path d="M2.8 15.4h5.8v5.8m12.6-5.8h-5.8v5.8M2.8 8.6h5.8V2.8m12.6 5.8h-5.8V2.8"/>',
  hide:'<path d="m3.6 3.6 16.8 16.8M5.75 6.7a15 15 0 0 0-4 5.3C4 17.1 9 20 14.4 18.6M9.7 5.3c5.8-1.1 10.6 2.1 12.6 6.7a16.1 16.1 0 0 1-3.1 4.6M9.6 9.6A3.4 3.4 0 0 0 14.4 14.4"/>',
  info:'<circle cx="12" cy="12" r="9.1"/><path d="M11.9 11v5.4M11.9 7.4v.3" stroke-width="2.15"/>',
  lights:'<path d="M3 7h4m4 0h10M3 17h10m4 0h4"/><circle cx="9" cy="7" r="2.2"/><circle cx="15" cy="17" r="2.2"/>',
  sun:'<circle cx="12" cy="12" r="4.2"/><path d="M12 1.5v2.2M12 20.3v2.2M1.5 12h2.2M20.3 12h2.2M4.5 4.5l1.6 1.6m11.8 11.8 1.6 1.6M4.5 19.5l1.6-1.6M17.9 6.1l1.6-1.6"/>',
  moon:'<path d="M21.4 14.5A9.9 9.9 0 0 1 9.5 2.6 9.55 9.55 0 1 0 21.4 14.5Z"/>',
  view:'<path d="m12 2 9.2 5v10L12 22l-9.2-5V7L12 2Zm0 10 9.2-5M12 22V12L2.8 7"/>',
  parts:'<path d="M3 7 12 2l9 5-9 5-9-5ZM3 12l9 5 9-5M3 17l9 5 9-5"/>',
  spin:'<path d="m7 14 3 3-3 3M9.9 17c-5.3-.4-8.6-2-8.6-4.4S6 8 12 8s10.7 2.1 10.7 4.6c0 2.1-3.8 4-8.5 4.4M12 3v9"/>',
  reset:'<path d="M3.2 4v6h6M3.2 10a9 9 0 1 1 1.7 8"/>',
  capture:'<path d="M8.1 6 10 3.6h4.1L16 6h3.9A2.1 2.1 0 0 1 22 8.1v10a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2v-10A2.1 2.1 0 0 1 4.1 6Z"/><circle cx="12" cy="12.9" r="4.1"/>',
  play:'<path d="m6.8 4 12.6 8-12.6 8Z" fill="currentColor"/>',
  pause:'<path d="M8.5 5v14m7-14v14" stroke-width="3.2"/>',
  zoom:'<circle cx="10" cy="10" r="6.5"/><path d="M10 7v6m-3-3h6m2 5 6 6"/>',
  grid:'<rect x="3" y="3" width="7" height="7" rx="1.3"/><rect x="14" y="3" width="7" height="7" rx="1.3"/><rect x="3" y="14" width="7" height="7" rx="1.3"/><rect x="14" y="14" width="7" height="7" rx="1.3"/>',
  open:'<path d="M6 18 18 6M7 6h11v11"/>',
  help:'<circle cx="12" cy="12" r="9"/><path d="M9.3 9c0-3.4 5.6-3.6 5.6-.1 0 2.4-2.9 2.1-2.9 4.9m0 3v.1"/>'
}
export const icon=(name:string)=>'<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">'+(paths[name]||'')+'</svg>'
export const btn=(id:string,glyph:string,text:string,show=false)=>'<button type="button" data-do="'+id+'" title="'+text+'" aria-label="'+text+'">'+icon(glyph)+(show?'<span>'+text+'</span>':'')+'</button>'
export const one=<T extends HTMLElement=HTMLElement>(selector:string,el:ParentNode=document)=>el.querySelector<T>(selector)!
export const many=<T extends HTMLElement=HTMLElement>(selector:string,el:ParentNode=document)=>Array.from(el.querySelectorAll<T>(selector))
export const pressed=(el:HTMLElement,active:boolean)=>el.setAttribute('aria-pressed',String(active))
