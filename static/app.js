async function getJson(url){const r=await fetch(url);return await r.json();}
function setBar(id,val){document.getElementById(id).style.width = Math.min(val,100)+'%';}

async function refreshKpis(){
  const d = await getJson('/api/kpis');
  document.getElementById('downtime').innerText = d.downtime + ' h';
  document.getElementById('cost_month').innerText = '$' + d.cost_month + 'k';
  document.getElementById('cost_week').innerText = '$' + d.cost_week + 'k';
  document.getElementById('microstops').innerText = d.microstops + ' h';
  document.getElementById('availability').innerText = d.availability + '%';
  document.getElementById('otif').innerText = d.otif + '%';
  document.getElementById('orders_risk').innerText = d.orders_risk;
  document.getElementById('clients_risk').innerText = d.clients_risk;
  document.getElementById('savings').innerText = '$' + d.savings + 'k';
  document.getElementById('backlog').innerText = d.backlog;

  document.getElementById('lbl_downtime').innerText = d.downtime + ' h'; setBar('bar_downtime', d.downtime*6);
  document.getElementById('lbl_availability').innerText = d.availability + '%'; setBar('bar_availability', d.availability);
  document.getElementById('lbl_quality').innerText = d.quality + '%'; setBar('bar_quality', d.quality);
  document.getElementById('lbl_recovery').innerText = d.recovery_rate + '%'; setBar('bar_recovery', d.recovery_rate);

  document.getElementById('line_critical').innerText = d.line_critical;
  document.getElementById('cause_top').innerText = d.cause_top;
  document.getElementById('plant_critical').innerText = d.plant_critical;
  document.getElementById('mii_events').innerText = d.mii_events;
  document.getElementById('me_orders').innerText = d.me_orders;
  document.getElementById('erp_cases').innerText = d.erp_cases;
  document.getElementById('margin_impact').innerText = '-' + d.margin_impact + ' pts';
  document.getElementById('sales_month').innerText = 'USD ' + d.sales_month + 'M';
  document.getElementById('cap_apps').innerText = d.cap_apps;
  document.getElementById('btp_flows').innerText = d.btp_flows;
  document.getElementById('plant_score').innerText = d.plant_score;
}

async function loadProfile(name){
  const data = await getJson('/api/profile/' + encodeURIComponent(name));
  const panel = document.getElementById('profilePanel');
  panel.style.borderLeftColor = data.info.color;
  panel.innerHTML = `
    <h3>${data.info.icon} ${data.info.title}</h3>
    <p>${data.info.summary}</p>
    <p><strong>Decisión clave:</strong> ${data.info.focus}</p>
    <p><small>Perfil: ${name} · Integración con SAP ERP, MII, ME, CAP y BTP</small></p>
  `;

  const qWrap = document.getElementById('questions');
  qWrap.innerHTML = '';
  data.questions.forEach(q => {
    const el = document.createElement('div');
    el.className = 'q-item';
    el.innerHTML = `<strong>${q.q}</strong><small>${q.kpi} · ${q.source}</small>`;
    el.onclick = () => showAnswer(q, data.info.color);
    qWrap.appendChild(el);
  });
  if(data.questions.length) showAnswer(data.questions[0], data.info.color);
}

function showAnswer(q,color){
  const panel = document.getElementById('answerPanel');
  panel.style.borderLeft = '8px solid ' + color;
  panel.innerHTML = `
    <h3>Respuesta automática</h3>
    <p><strong>${q.q}</strong></p>
    <div class="pill">${q.kpi}</div>
    <p>${q.a}</p>
    <p><strong>Acción sugerida:</strong> ${q.action}</p>
    <p><strong>Fuente SAP:</strong> ${q.source}</p>
  `;
}

async function runSim(sap){
  const data = await getJson('/api/sim/' + sap);
  document.getElementById('simResult').innerText = `${data.title}\n\n${data.message}\n\nEndpoint: ${data.endpoint}\n\n${JSON.stringify(data.payload, null, 2)}`;
}

async function loadActions(){
  const items = await getJson('/api/actions');
  const wrap = document.getElementById('actions');
  wrap.innerHTML = '';
  items.forEach(a => {
    const el = document.createElement('div');
    el.className = 'act';
    el.style.borderLeftColor = a.color;
    el.innerHTML = `<strong>${a.prio} · ${a.area}</strong><span>${a.text} — ${a.owner}</span>`;
    wrap.appendChild(el);
  });
}

refreshKpis();
loadProfile('Gerencia');
runSim('ERP');
loadActions();
setInterval(refreshKpis, 2200);
