const API_BASE = "http://localhost:8000/api";

async function fetchJSON(url){
  const r = await fetch(url);
  if(!r.ok) throw new Error(await r.text());
  return r.json();
}

async function populateCountries(){
  const sel = document.getElementById("countrySelect");
  sel.innerHTML = '<option value="">Loading...</option>';
  try{
    const data = await fetchJSON(`${API_BASE}/countries`);
    sel.innerHTML = data.map(c => `<option value="${c.iso3}">${c.name} (${c.iso3})</option>`).join("");
    if(sel.options.length) sel.selectedIndex = 0;
  }catch(err){
    sel.innerHTML = '<option value="">Error loading</option>';
    console.error(err);
  }
}

let chart = null;
function renderLineChart(labels, datasets, title="Chart"){
  const ctx = document.getElementById("mainChart").getContext("2d");
  if(chart) chart.destroy();
  chart = new Chart(ctx, {
    type: 'line',
    data: { labels, datasets },
    options: {
      responsive: true,
      plugins: {
        title: { display: true, text: title }
      },
      scales: {
        y: { beginAtZero: false }
      }
    }
  });
}

document.getElementById("btnTrend").addEventListener("click", async ()=>{
  const iso3 = document.getElementById("countrySelect").value;
  const indicator = document.getElementById("indicatorSelect").value;
  const from = parseInt(document.getElementById("fromYear").value);
  const to = parseInt(document.getElementById("toYear").value);
  if(!iso3){ alert("Select country"); return; }
  try{
    const resp = await fetchJSON(`${API_BASE}/indicator/${iso3}/${indicator}`);
    const filtered = resp.series.filter(s => s.year >= from && s.year <= to);
    const labels = filtered.map(s => s.year);
    const ds = [{ label: `${indicator}`, data: filtered.map(s => s.value), tension:0.2 }];
    renderLineChart(labels, ds, `${iso3} — ${indicator} (${from}–${to})`);
  }catch(e){
    alert("Error: "+e.message);
  }
});

document.getElementById("btnCompare").addEventListener("click", async ()=>{
  const iso3 = document.getElementById("countrySelect").value;
  const indicator = document.getElementById("indicatorSelect").value;
  const from = parseInt(document.getElementById("fromYear").value);
  const to = parseInt(document.getElementById("toYear").value);
  if(!iso3){ alert("Select country"); return; }
  try{
    const [indResp, happyResp] = await Promise.all([
      fetchJSON(`${API_BASE}/indicator/${iso3}/${indicator}`),
      fetchJSON(`${API_BASE}/happiness/${iso3}`)
    ]);
    const indSeries = indResp.series.filter(s => s.year >= from && s.year <= to);
    const hSeries = happyResp.series.filter(s => s.year >= from && s.year <= to);
    const yearsSet = new Set([...indSeries.map(s=>s.year), ...hSeries.map(s=>s.year)]);
    const years = Array.from(yearsSet).sort((a,b)=>a-b);
    const indMap = new Map(indSeries.map(s=>[s.year,s.value]));
    const hMap = new Map(hSeries.map(s=>[s.year,s.value]));
    const indValues = years.map(y => indMap.get(y) ?? null);
    const hValues = years.map(y => hMap.get(y) ?? null);
    const datasets = [
      { label: indicator, data: indValues, tension:0.2, yAxisID:'y' },
      { label: 'Happiness score', data: hValues, tension:0.2, yAxisID:'y1' }
    ];
    if(chart) chart.destroy();
    const ctx = document.getElementById("mainChart").getContext("2d");
    chart = new Chart(ctx, {
      type: 'line',
      data: { labels: years, datasets },
      options: {
        responsive: true,
        plugins: { title: { display: true, text: `${iso3}: ${indicator} vs Happiness (${from}-${to})`} },
        scales: {
          y: { type:'linear', display:true, position:'left' },
          y1: { type:'linear', display:true, position:'right', grid: { drawOnChartArea:false } }
        }
      }
    });
  }catch(e){
    console.error(e);
    alert("Error loading series");
  }
});

populateCountries();
