const form = document.querySelector('#raceForm');
const errorMessage = document.querySelector('#errorMessage');
const emptyState = document.querySelector('#emptyState');
const resultContent = document.querySelector('#resultContent');
const chart = document.querySelector('#strategyChart');
const chartEmpty = document.querySelector('#chartEmpty');

function readConfig() {
  const config = {
    laps: Number(document.querySelector('#raceLaps').value),
    pitMin: Number(document.querySelector('#pitMin').value),
    pitMax: Number(document.querySelector('#pitMax').value),
    mode: document.querySelector('#mode').value,
    tires: [
      {
        name: 'Soft', key: 'soft',
        base: Number(document.querySelector('#softBase').value),
        degradation: Number(document.querySelector('#softDeg').value),
        maxStint: Number(document.querySelector('#softMax').value),
      },
      {
        name: 'Medium', key: 'medium',
        base: Number(document.querySelector('#mediumBase').value),
        degradation: Number(document.querySelector('#mediumDeg').value),
        maxStint: Number(document.querySelector('#mediumMax').value),
      },
    ],
  };

  if (!Number.isInteger(config.laps) || config.laps < 2) {
    throw new Error('Длина гонки должна быть целым числом от 2.');
  }
  if (!Number.isFinite(config.pitMin) || !Number.isFinite(config.pitMax) || config.pitMin < 0 || config.pitMax < config.pitMin) {
    throw new Error('Проверьте диапазон времени пит-стопа: значения должны быть неотрицательными, максимум не меньше минимума.');
  }
  for (const tire of config.tires) {
    if (!Number.isFinite(tire.base) || tire.base <= 0) {
      throw new Error(`Базовое время для ${tire.name} должно быть больше нуля.`);
    }
    if (!Number.isFinite(tire.degradation) || tire.degradation < 0) {
      throw new Error(`Износ ${tire.name} должен быть неотрицательным числом.`);
    }
    if (!Number.isInteger(tire.maxStint) || tire.maxStint < 1) {
      throw new Error(`Максимальный отрезок ${tire.name} должен быть положительным целым числом.`);
    }
  }
  return config;
}

function stintTime(tire, laps) {
  return laps * tire.base + tire.degradation * laps * (laps - 1) / 2;
}

function calculate(config) {
  const pitLoss = config.mode === 'expected'
    ? (config.pitMin + config.pitMax) / 2
    : config.pitMax;
  const candidates = [];
  for (const [first, second] of [[config.tires[0], config.tires[1]], [config.tires[1], config.tires[0]]]) {
    for (let stop = 1; stop < config.laps; stop += 1) {
      const secondLaps = config.laps - stop;
      if (stop > first.maxStint || secondLaps > second.maxStint) continue;
      const firstTime = stintTime(first, stop);
      const secondTime = stintTime(second, secondLaps);
      candidates.push({
        first, second, stop, secondLaps, firstTime, secondTime,
        pitLoss, total: firstTime + secondTime + pitLoss,
      });
    }
  }
  if (!candidates.length) throw new Error('Нет допустимой стратегии. Увеличьте лимиты отрезков или измените длину гонки.');
  const best = Math.min(...candidates.map(item => item.total));
  const winners = candidates.filter(item => Math.abs(item.total - best) < 1e-8);
  return { winners, candidates, best, pitLoss };
}

function formatSeconds(value) {
  return value.toLocaleString('ru-RU', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
}

function renderResults(config, result) {
  emptyState.hidden = true;
  resultContent.hidden = false;
  chartEmpty.hidden = true;
  document.querySelector('#modeChip').textContent = config.mode === 'expected' ? 'СРЕДНЕЕ' : 'ХУДШИЙ СЛУЧАЙ';
  document.querySelector('#bestTime').textContent = formatSeconds(result.best);
  document.querySelector('#bestLap').textContent = result.winners[0].stop;

  const winner = result.winners[0];
  document.querySelector('#strategyLine').innerHTML = `
    <span class="tyre-pill ${winner.first.key}">${winner.first.name}</span>
    <span class="strategy-arrow">→</span>
    <span class="tyre-pill ${winner.second.key}">${winner.second.name}</span>
    <span class="strategy-arrow">·</span>
    <span>${winner.stop} + ${winner.secondLaps} кругов</span>`;
  document.querySelector('#resultDetails').innerHTML = `
    <div>Отрезок 1<strong>${formatSeconds(winner.firstTime)} с</strong></div>
    <div>Пит-стоп<strong>+ ${formatSeconds(result.pitLoss)} с</strong></div>
    <div>Отрезок 2<strong>${formatSeconds(winner.secondTime)} с</strong></div>
    <div>Допустимых планов<strong>${result.candidates.length}</strong></div>`;
  document.querySelector('#tiesNote').textContent = result.winners.length > 1
    ? `Найдено равнооптимальных вариантов: ${result.winners.length}. Круги остановки: ${result.winners.map(item => `${item.stop} (${item.first.name} → ${item.second.name})`).join('; ')}.`
    : 'Найден один оптимальный вариант.';
  drawChart(config, result.candidates, result.winners);
}

function drawChart(config, candidates, winners) {
  const rect = chart.getBoundingClientRect();
  const ratio = window.devicePixelRatio || 1;
  chart.width = Math.max(1, Math.round(rect.width * ratio));
  chart.height = Math.max(1, Math.round(rect.height * ratio));
  const ctx = chart.getContext('2d');
  ctx.scale(ratio, ratio);
  const width = rect.width;
  const height = rect.height;
  const min = Math.min(...candidates.map(item => item.total));
  const max = Math.max(...candidates.map(item => item.total));
  const pad = { left: 42, right: 12, top: 15, bottom: 24 };
  const plotW = width - pad.left - pad.right;
  const plotH = height - pad.top - pad.bottom;
  const range = Math.max(max - min, 1);
  const x = stop => pad.left + (stop - 1) * plotW / Math.max(config.laps - 2, 1);
  const y = value => pad.top + (max - value) / range * plotH;

  ctx.clearRect(0, 0, width, height);
  ctx.font = '9px DM Mono, monospace';
  ctx.fillStyle = '#777881';
  ctx.strokeStyle = '#303138';
  ctx.lineWidth = 1;
  for (let i = 0; i <= 3; i += 1) {
    const yy = pad.top + plotH * i / 3;
    const labelValue = max - (max - min) * i / 3;
    ctx.beginPath(); ctx.moveTo(pad.left, yy); ctx.lineTo(width - pad.right, yy); ctx.stroke();
    ctx.fillText(labelValue.toFixed(1), 0, yy + 3);
  }
  const series = [
    { key: 'soft', color: '#d8ff3e' },
    { key: 'medium', color: '#6ca6ff' },
  ];
  for (const item of series) {
    const points = candidates.filter(candidate => candidate.first.key === item.key)
      .sort((a, b) => a.stop - b.stop);
    ctx.beginPath();
    points.forEach((point, index) => index
      ? ctx.lineTo(x(point.stop), y(point.total))
      : ctx.moveTo(x(point.stop), y(point.total)));
    ctx.strokeStyle = item.color; ctx.lineWidth = 2; ctx.stroke();
    const winningStops = new Set(winners.filter(winner => winner.first.key === item.key).map(winner => winner.stop));
    points.forEach(point => {
      ctx.beginPath(); ctx.arc(x(point.stop), y(point.total), winningStops.has(point.stop) ? 4 : 2.5, 0, Math.PI * 2);
      ctx.fillStyle = winningStops.has(point.stop) ? item.color : '#85868e'; ctx.fill();
    });
  }
  ctx.fillStyle = '#777881';
  ctx.fillText('1', pad.left, height - 4);
  const last = String(config.laps - 1);
  ctx.fillText(last, width - pad.right - ctx.measureText(last).width, height - 4);
}

form.addEventListener('submit', event => {
  event.preventDefault();
  errorMessage.textContent = '';
  try {
    const config = readConfig();
    renderResults(config, calculate(config));
  } catch (error) {
    errorMessage.textContent = error.message;
  }
});

document.querySelector('#resetButton').addEventListener('click', () => {
  form.reset();
  errorMessage.textContent = '';
  emptyState.hidden = false;
  resultContent.hidden = true;
  chartEmpty.hidden = false;
  const ctx = chart.getContext('2d');
  ctx.clearRect(0, 0, chart.width, chart.height);
});

window.addEventListener('resize', () => {
  if (!resultContent.hidden) {
    try { const config = readConfig(); renderResults(config, calculate(config)); } catch (_) { /* оставляем текущий результат */ }
  }
});
