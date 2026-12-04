/* 首頁「每日速報」上方：鋼鐵製程線條小動畫。
   十個製程場景依日期輪替（台北時間，每天換一站），橘色線條逐筆勾勒後持續小幅動態；
   下方十個小點可切換瀏覽其他製程。尊重「減少動態效果」設定（直接顯示完成圖）。 */
(function () {
  var box = document.getElementById('proc');
  if (!box) return;

  // 每個場景：t 名稱、en 英文、d 說明、s SVG 內容（viewBox 0 0 600 180，地面 y=160）
  // 動態 class：flow 流動虛線、spin 旋轉、flick 閃爍、rise 上升煙、slide 平移、bob 上下擺動
  var G = '<path d="M0 160H600"/>';
  var S = [
    { t: '原料場', en: 'RAW MATERIALS',
      d: '鐵礦砂與煤由海運進港，卸船機卸料、輸送帶送往料場堆存混勻，是一貫作業鋼廠的起點。',
      s: '<path class="flow" d="M0 168Q15 164 30 168T60 168T90 168T120 168T150 168"/>' +
         '<path d="M18 140H122L110 158H30Z"/><path d="M40 140V120H66V140"/><path d="M48 120V112"/>' +
         '<path d="M140 160V58"/><path d="M140 62L52 72"/><path d="M140 84L162 160"/>' +
         '<g class="bob"><path d="M84 68V98"/><path d="M76 98H92L88 108H80Z"/></g>' +
         '<path d="M160 112L330 82"/><path d="M160 120L330 90"/><path class="flow" d="M162 108L328 78"/>' +
         '<path d="M330 160L382 108L434 160"/><path d="M420 160L474 114L528 160"/>' +
         '<path d="M474 160V128L566 96"/><circle cx="474" cy="128" r="5"/>' + G },
    { t: '煉焦', en: 'COKE MAKING',
      d: '煤在焦爐中隔絕空氣乾餾約 18 小時，煉成支撐高爐料柱、提供熱量與還原劑的焦炭。',
      s: '<path d="M90 160V86H380V160"/><path d="M90 100H380"/>' +
         '<path d="M112 100V160M134 100V160M156 100V160M178 100V160M200 100V160M222 100V160M244 100V160M266 100V160M288 100V160M310 100V160M332 100V160M354 100V160"/>' +
         '<path d="M70 160V60H90"/><path d="M60 60H100"/>' +
         '<path d="M420 160V30H436V160"/><path d="M500 160V96H540V160"/><path d="M494 96L520 78L546 96"/>' +
         '<g class="rise"><path d="M428 26Q420 16 430 8T426 -10"/></g><g class="rise r2"><path d="M520 74Q512 64 522 56"/></g>' +
         '<g class="slide"><path d="M140 70H190V82H140Z"/></g>' + G },
    { t: '燒結', en: 'SINTERING',
      d: '粉礦配上石灰石與焦粉，點火燒結成多孔的燒結礦，讓高爐透氣良好、還原更有效率。',
      s: '<circle class="spin" cx="100" cy="116" r="22"/><circle class="spin" cx="480" cy="116" r="22"/>' +
         '<path d="M100 94H480M100 138H480"/><path class="flow" d="M104 90H476"/>' +
         '<path d="M180 94V66H260V94"/><path class="flick" d="M196 90L204 78L212 90M222 90L230 74L238 90"/>' +
         '<path d="M150 138V154M210 138V154M270 138V154M330 138V154M390 138V154"/><path d="M140 154H420"/>' +
         '<path d="M540 160V40H556V160"/><path d="M420 154H548"/>' +
         '<g class="rise"><path d="M548 36Q540 26 550 18"/></g>' + G },
    { t: '高爐', en: 'BLAST FURNACE',
      d: '熱風由風口吹入，焦炭燃燒產生的一氧化碳把鐵礦還原成鐵；每隔數小時開口出鐵，鐵水約 1,500°C。',
      s: '<path d="M252 160V142L236 118L258 42V30H302V42L324 118L308 142V160"/><path d="M236 118H324M252 142H308"/>' +
         '<path d="M262 30V16H298V30"/><path d="M298 22L440 150"/><path d="M432 150H460"/>' +
         '<path d="M60 160V96A16 16 0 0 1 92 96V160"/><path d="M104 160V96A16 16 0 0 1 136 96V160"/><path d="M148 160V96A16 16 0 0 1 180 96V160"/>' +
         '<path d="M76 80V72H344V112L326 118"/>' +
         '<path d="M252 150L218 140"/><path class="flow" d="M218 140V150"/>' +
         '<path d="M140 154Q140 138 160 138H198Q222 138 222 154Z"/><path d="M208 138V134H228V138"/><circle cx="154" cy="157" r="3"/><circle cx="206" cy="157" r="3"/>' +
         '<path class="flick" d="M214 130L206 120M222 130L230 118M218 128V114"/>' + G },
    { t: '轉爐煉鋼', en: 'BASIC OXYGEN FURNACE',
      d: '鐵水兌入轉爐，氧槍高速吹氧去除碳與雜質，約 15～20 分鐘就把一爐鐵水煉成鋼水。',
      s: '<path d="M250 70L236 96V140Q236 156 252 156H348Q364 156 364 140V96L350 70Z"/>' +
         '<path d="M220 118H236M364 118H380"/><path d="M212 160V112H228M388 160V112H372"/>' +
         '<path d="M300 10V96"/><path class="flow" d="M300 14V92"/>' +
         '<path class="flick" d="M284 62L270 44M316 62L330 44M292 58L286 38M308 58L314 38M300 60V36"/>' +
         '<path d="M440 160L452 112H512L524 160Z"/><path d="M446 112H518"/>' +
         '<path d="M96 160V128H160V160"/><path d="M88 128H168"/>' + G },
    { t: '電弧爐', en: 'ELECTRIC ARC FURNACE',
      d: '三根石墨電極放電產生高溫電弧熔化廢鋼，碳排放遠低於高爐－轉爐流程，是減碳的主力路線。',
      s: '<path d="M200 110V148Q200 158 212 158H388Q400 158 400 148V110"/><path d="M190 110H410"/>' +
         '<path d="M210 110Q300 70 390 110"/>' +
         '<path d="M264 30V100M300 22V96M336 30V100"/><path d="M250 30H350"/>' +
         '<path class="flick" d="M264 100L258 112L268 118L262 130M300 96L306 110L296 118L304 132M336 100L342 112L332 120L338 132"/>' +
         '<path d="M500 20V40"/><g class="bob"><path d="M500 40V52"/><path d="M470 52H530L520 96H480Z"/><path d="M482 66L494 60L506 70L518 62"/></g>' +
         '<path d="M420 20H580"/>' + G },
    { t: '連續鑄造', en: 'CONTINUOUS CASTING',
      d: '鋼水經盛鋼桶、中間包注入水冷結晶器，邊凝固邊拉出彎弧鑄道，再切割成扁鋼胚。',
      s: '<path d="M120 16H200L192 56H128Z"/><path d="M160 56V70"/><path class="flow" d="M160 58V70"/>' +
         '<path d="M110 70H210V84H110Z"/><path d="M160 84V96"/><path d="M150 96H170V112H150Z"/>' +
         '<path d="M152 112Q156 146 210 150H560"/><path d="M168 112Q170 136 212 140H560"/>' +
         '<circle class="spin" cx="170" cy="132" r="5"/><circle class="spin" cx="190" cy="144" r="5"/><circle class="spin" cx="240" cy="154" r="5"/><circle class="spin" cx="290" cy="154" r="5"/><circle class="spin" cx="340" cy="154" r="5"/>' +
         '<path class="flick" d="M400 136L392 126M404 134L410 122M402 132V120"/>' +
         '<g class="slide"><path d="M440 140H520V150H440Z"/></g>' + G },
    { t: '熱軋', en: 'HOT ROLLING',
      d: '扁鋼胚在加熱爐升溫到約 1,200°C，經粗軋、精軋機一路軋薄，最後捲成熱軋鋼捲。',
      s: '<path d="M20 150V92H110V150"/><path class="flick" d="M40 140L48 126L56 140M70 140L78 122L86 140"/>' +
         '<path d="M110 134H520"/><path class="flow" d="M114 130H516"/>' +
         '<circle class="spin" cx="170" cy="118" r="14"/><circle class="spin" cx="170" cy="150" r="14"/>' +
         '<circle class="spin" cx="260" cy="120" r="12"/><circle class="spin" cx="260" cy="148" r="12"/>' +
         '<circle class="spin" cx="330" cy="120" r="12"/><circle class="spin" cx="330" cy="148" r="12"/>' +
         '<circle class="spin" cx="400" cy="120" r="12"/><circle class="spin" cx="400" cy="148" r="12"/>' +
         '<path d="M150 100V170M190 100V170M244 104V166M276 104V166M314 104V166M346 104V166M384 104V166M416 104V166"/>' +
         '<g class="spin"><circle cx="552" cy="134" r="22"/><circle cx="552" cy="134" r="14"/><circle cx="552" cy="134" r="6"/><path d="M552 112V122"/></g>' + G },
    { t: '冷軋與鍍鋅', en: 'COLD ROLLING & GALVANIZING',
      d: '熱軋鋼捲酸洗去鏽皮後在常溫軋得更薄更平，再經連續退火或熱浸鍍鋅，成為汽車與家電用鋼。',
      s: '<g class="spin"><circle cx="50" cy="120" r="24"/><circle cx="50" cy="120" r="12"/><path d="M50 96V108"/></g>' +
         '<path d="M50 96H170"/><path class="flow" d="M54 92H166"/>' +
         '<circle class="spin" cx="190" cy="84" r="12"/><circle class="spin" cx="190" cy="112" r="12"/><path d="M174 70V126M206 70V126"/>' +
         '<path d="M202 98H300L330 150L360 98H470"/>' +
         '<path d="M290 120H370V158H290Z"/><path class="flow" d="M294 132Q310 128 330 132T366 132"/>' +
         '<path d="M312 104H322M338 104H348"/>' +
         '<g class="spin"><circle cx="530" cy="120" r="24"/><circle cx="530" cy="120" r="14"/><circle cx="530" cy="120" r="5"/></g><path d="M470 98H506"/>' + G },
    { t: '檢驗出貨', en: 'SHIPPING',
      d: '鋼捲經檢驗、包裝後由天車吊運，以卡車或船運交到汽車、家電、營建與機械等下游客戶手中。',
      s: '<path d="M40 160V30M560 160V30M30 30H570"/><path d="M40 46H560"/>' +
         '<g class="slide2"><path d="M200 30V58"/><path d="M188 58H212"/><circle cx="200" cy="78" r="18"/><circle cx="200" cy="78" r="8"/></g>' +
         '<circle cx="110" cy="142" r="18"/><circle cx="110" cy="142" r="7"/><circle cx="152" cy="142" r="18"/><circle cx="152" cy="142" r="7"/><circle cx="131" cy="110" r="18"/><circle cx="131" cy="110" r="7"/>' +
         '<path d="M330 140H470V112H500L520 128V140H530"/><path d="M470 112V140"/>' +
         '<circle class="spin" cx="360" cy="150" r="10"/><circle class="spin" cx="440" cy="150" r="10"/><circle class="spin" cx="500" cy="150" r="10"/>' +
         '<circle cx="390" cy="120" r="16"/><circle cx="390" cy="120" r="6"/>' + G }
  ];

  var TPE = new Date(Date.now() + 8 * 3600e3), day = Math.floor(Date.UTC(TPE.getUTCFullYear(), TPE.getUTCMonth(), TPE.getUTCDate()) / 864e5);
  var cur = day % S.length;
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;

  var svg = box.querySelector('svg'), ttl = box.querySelector('.pr-t'), desc = box.querySelector('.pr-d'), en = box.querySelector('.pr-en'), dots = box.querySelector('.pr-dots');
  S.forEach(function (sc, i) {
    var b = document.createElement('button'); b.type = 'button'; b.title = (i + 1) + '. ' + sc.t; b.setAttribute('aria-label', '第 ' + (i + 1) + ' 站：' + sc.t);
    b.addEventListener('click', function () { show(i); });
    dots.appendChild(b);
  });

  function show(i) {
    cur = i; var sc = S[i];
    svg.innerHTML = sc.s;
    // 靜態線條逐筆勾勒；動態元件在勾勒後淡入並開始循環
    var shapes = svg.querySelectorAll('path,circle,rect,line,polyline'), n = 0;
    [].forEach.call(shapes, function (el) {
      var loop = el.closest('.flow,.spin,.flick,.rise,.slide,.slide2,.bob');
      if (loop || el.classList.contains('flow')) return;
      el.setAttribute('pathLength', '1'); el.classList.add('dr');
      el.style.animationDelay = (reduce ? 0 : Math.min(n++ * 0.06, 1.2)) + 's';
    });
    ttl.textContent = sc.t; en.textContent = sc.en + ' · ' + (i + 1) + '/' + S.length; desc.textContent = sc.d;
    box.classList.remove('on'); void box.offsetWidth; box.classList.add('on');
    [].forEach.call(dots.children, function (b, k) { b.setAttribute('aria-pressed', k === i ? 'true' : 'false'); });
  }
  show(cur);
})();
