const BASE = location.pathname.replace(/\/+$/, '');
const area = document.getElementById('result-area');
const PLACEHOLDER = '<p class="placeholder">Нажмите кнопку слева, чтобы увидеть результат</p>';
const fmt = new Intl.NumberFormat('ru-RU', { maximumFractionDigits: 2 });

const CAPTIONS = {
  hist: 'Histogram: пунктир — среднее, штрихпунктир — медиана (те же значения, что у кнопок)',
  bar:  'Bar: средняя цена по категориям; линия — невзвешенное среднее по категориям'
};

let lastObjectUrl = null;

function render(html) {
  if (lastObjectUrl) { URL.revokeObjectURL(lastObjectUrl); lastObjectUrl = null; }
  area.innerHTML = html;
}

function showError(message) {
  render(`<p class="error">Ошибка: ${message}</p>`);
}

async function loadMetric(metric) {
  render('<p class="loading">Загрузка…</p>');
  try {
    const response = await fetch(`${BASE}/api/metric/${metric}`);
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || `HTTP ${response.status}`);
    render(`<article class="stat-card">
              <p class="label">${data.label}</p>
              <p class="value">${fmt.format(data.value)} ${data.unit}</p>
            </article>`);
  } catch (err) {
    showError(err.message);
  }
}

async function loadChart(kind) {
  render('<p class="loading">Строим график…</p>');
  try {
    const response = await fetch(`${BASE}/api/chart/${kind}`);
    if (!response.ok) {
      const data = await response.json().catch(() => ({}));
      throw new Error(data.error || `HTTP ${response.status}`);
    }
    const blob = await response.blob();
    const url = URL.createObjectURL(blob);
    render(`<figure class="chart-container">
              <img src="${url}" alt="График">
              <figcaption>${CAPTIONS[kind] || ''}</figcaption>
            </figure>`);
    lastObjectUrl = url;      // освободим при следующей вставке
  } catch (err) {
    showError(err.message);
  }
}

// Делегирование: один обработчик на весь сайдбар
document.querySelector('aside.controls').addEventListener('click', (event) => {
  const btn = event.target.closest('button.action-btn');
  if (!btn) return;

  if (btn.id === 'clear-btn') { render(PLACEHOLDER); return; }
  if (btn.dataset.action === 'metric') loadMetric(btn.dataset.metric);
  if (btn.dataset.action === 'chart')  loadChart(btn.dataset.kind);
});
