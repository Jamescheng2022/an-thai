const fs = require('node:fs');
const path = require('node:path');

// Static HTML cannot read runtime environment variables. Add the Google tag
// to built output only, after all translated pages have been generated.
module.exports = function injectAnalytics(output, env = process.env) {
  const id = (env.NEXT_PUBLIC_GA_MEASUREMENT_ID || '').trim();
  if (env.VERCEL_ENV !== 'production' || !/^G-[A-Z0-9]+$/.test(id) || /^G-X+$/.test(id)) return;
  const debug = env.GA4_DEBUG_MODE === 'true';
  const script = `(function(){
    var localDebug=${JSON.stringify(debug)} && (location.hostname==='localhost'||location.hostname==='127.0.0.1');
    if(location.hostname!=='an-thai.com'&&location.hostname!=='www.an-thai.com'&&!localDebug)return;
    var key='ga4_analytics_consent_v1', choice=null;
    try{choice=localStorage.getItem(key);}catch(e){}
    window.ANTHAI_GA_CONSENT=choice==='granted'?'granted':(choice==='denied'?'denied':'unset');
    function load(){
      if(document.getElementById('ga4-library'))return;
      window.dataLayer=window.dataLayer||[];
      window.gtag=window.gtag||function(){window.dataLayer.push(arguments);};
      window.gtag('consent','default',{analytics_storage:'granted',ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied'});
      window.gtag('set',{allow_google_signals:false,allow_ad_personalization_signals:false${debug ? ",traffic_type:'internal'" : ""}});
      window.gtag('js',new Date());
      window.gtag('config',${JSON.stringify(id)},{debug_mode:${JSON.stringify(debug)}});
      window.ANTHAI_GA_READY=false;
      var tag=document.createElement('script');tag.id='ga4-library';tag.async=true;
      tag.onload=function(){window.ANTHAI_GA_READY=true;if(typeof window.ANTHAI_FLUSH_TRACK==='function')window.ANTHAI_FLUSH_TRACK();};
      tag.src='https://www.googletagmanager.com/gtag/js?id='+${JSON.stringify(id)};
      document.head.appendChild(tag);
    }
    var isZh=location.pathname.indexOf('/zh/')===0||location.pathname==='/zh'||(document.documentElement&&document.documentElement.lang||'').toLowerCase().indexOf('zh')===0;
    var isTh=!isZh&&(location.pathname.indexOf('/th/')===0||location.pathname==='/th'||(document.documentElement&&document.documentElement.lang||'').toLowerCase().indexOf('th')===0);
    var copy=isZh?{
      aria:'分析偏好设置',
      prompt:'是否允许使用 Google Analytics Cookie 以帮助我们了解网站访问情况？在您明确允许前，可选分析功能将保持关闭。您随时可以更改此设置。',
      privacy:'Google 隐私权政策',
      allow:'允许分析',
      reject:'拒绝分析',
      onOff:'分析统计：已开启 — 点击关闭',
      offOn:'分析统计：已关闭 — 点击开启'
    }:isTh?{
      aria:'การตั้งค่าการวิเคราะห์เว็บไซต์',
      prompt:'อนุญาตให้ใช้คุกกี้ Google Analytics เพื่อช่วยทำความเข้าใจการเยี่ยมชมเว็บไซต์หรือไม่? ระบบวิเคราะห์เสริมจะปิดอยู่จนกว่าคุณจะอนุญาต และคุณสามารถเปลี่ยนตัวเลือกได้ตลอดเวลา',
      privacy:'นโยบายความเป็นส่วนตัวของ Google',
      allow:'อนุญาตการวิเคราะห์',
      reject:'ปฏิเสธการวิเคราะห์',
      onOff:'การวิเคราะห์: เปิด — คลิกเพื่อปิด',
      offOn:'การวิเคราะห์: ปิด — คลิกเพื่ออนุญาต'
    }:{
      aria:'Analytics preferences',
      prompt:'Allow Google Analytics cookies to help us understand visits? Optional analytics stays off until you allow it. You can change this choice at any time.',
      privacy:'Google privacy policy',
      allow:'Allow analytics',
      reject:'Reject analytics',
      onOff:'Analytics: on — turn off',
      offOn:'Analytics: off — allow'
    };
    var box=document.createElement('section');box.setAttribute('aria-label',copy.aria);
    box.style.cssText='position:fixed;bottom:0;left:0;right:0;z-index:1000;padding:12px 24px;background:#ffffff;color:#0e1b2a;border-top:1px solid #dce1e6;box-shadow:0 -4px 18px rgba(11,31,51,0.08);display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:12px 20px;font-size:14px;line-height:1.45';
    function choose(value){
      try{localStorage.setItem(key,value);}catch(e){return;}
      window.ANTHAI_GA_CONSENT=value;
      if(Array.isArray(window.ANTHAI_PENDING_TRACK))window.ANTHAI_PENDING_TRACK.length=0;
      if(choice==='granted'&&value==='denied'){location.reload();return;}
      choice=value;render();if(value==='granted')load();
    }
    function button(label,value){var el=document.createElement('button');el.type='button';el.textContent=label;el.setAttribute('data-consent-choice',value);var isPrimary=value==='granted';el.style.cssText=isPrimary?'padding:8px 16px;background:#0b4f8a;color:#ffffff;border:1px solid #0b4f8a;border-radius:4px;font-size:13px;font-weight:600;cursor:pointer':'padding:8px 16px;background:#ffffff;color:#0e1b2a;border:1px solid #dce1e6;border-radius:4px;font-size:13px;font-weight:500;cursor:pointer';el.onclick=function(){choose(value);};return el;}
    function render(){
      box.replaceChildren();
      if(choice===null){
        var textWrap=document.createElement('div');textWrap.style.cssText='flex:1 1 320px;min-width:0;max-width:780px';
        var p=document.createElement('p');p.textContent=copy.prompt;p.style.cssText='margin:0 8px 0 0;display:inline;color:#3b4a5a';textWrap.appendChild(p);
        var link=document.createElement('a');link.href='https://policies.google.com/privacy';link.textContent=copy.privacy;link.style.cssText='color:#0b4f8a;text-decoration:underline;font-size:13px;white-space:nowrap';textWrap.appendChild(link);
        box.appendChild(textWrap);
        var actions=document.createElement('div');actions.style.cssText='display:flex;flex-wrap:wrap;gap:8px;align-items:center';
        actions.appendChild(button(copy.allow,'granted'));actions.appendChild(button(copy.reject,'denied'));
        box.appendChild(actions);
      } else {
        box.style.cssText='position:static;display:block;max-width:none;padding:10px 24px;margin:0;text-align:right;background:#081726;color:#cbd5e1;border:0;box-shadow:none';
        var prefBtn=button(choice==='granted'?copy.onOff:copy.offOn,choice==='granted'?'denied':'granted');
        prefBtn.style.cssText='margin:0;padding:5px 12px;background:transparent;color:#cbd5e1;border:1px solid rgba(255,255,255,0.22);border-radius:4px;font-size:12px;line-height:1.4;cursor:pointer';
        box.appendChild(prefBtn);
      }
    }
    window.addEventListener('storage',function(e){if(e.key===key)location.reload();});
    render();document.body.appendChild(box);if(choice==='granted')load();
  })();`;
  fs.writeFileSync(path.join(output, 'assets/js/ga4.js'), script);
  function visit(dir) {
    for (const entry of fs.readdirSync(dir, {withFileTypes: true})) {
      const file = path.join(dir, entry.name);
      if (entry.isDirectory()) visit(file);
      else if (entry.name.endsWith('.html') && entry.name !== '404.html') {
        const html = fs.readFileSync(file, 'utf8');
        if (!html.includes('id="ga4-loader"')) {
          fs.writeFileSync(file, html.replace('</head>', '<script id="ga4-loader" src="/assets/js/ga4.js" defer></script>\n</head>'));
        }
      }
    }
  }
  visit(output);
};
