/**
 * Code Quality Assessment Tool - Frontend Application v1.0.0
 *
 * Логирование в стиле проекта:
 * 🟢 SUCCESS | 🟡 INFO | 🟠 WARNING | 🔴 ERROR
 */

class Logger {
    static log(type, message, data = null) {
        const timestamp = new Date().toISOString().slice(11, 19);
        const badge = type === 'SUCCESS' ? '🟢' :
                     type === 'INFO' ? '🟡' :
                     type === 'WARNING' ? '🟠' : '🔴';

        console.log(`[${timestamp}] ${badge} ${message}`, data || '');
    }

    static success(message, data) { this.log('SUCCESS', message, data); }
    static info(message, data) { this.log('INFO', message, data); }
    static warning(message, data) { this.log('WARNING', message, data); }
    static error(message, data) { this.log('ERROR', message, data); }
}

class CodeAnalyzer {
    constructor() {
        Logger.info('🚀 Инициализация CodeAnalyzer');
        this.init();
    }

    init() {
        this.elements = {
            codeInput: document.getElementById('codeInput'),
            zipInput: document.getElementById('zipInput'),
            analyzeBtn: document.getElementById('analyzeBtn'),
            loading: document.getElementById('loading'),
            result: document.getElementById('result'),
            error: document.getElementById('error'),
            finalScore: document.getElementById('finalScore'),
            metricsList: document.getElementById('metricsList'),
            reportId: document.getElementById('reportId'),
            reportLink: document.getElementById('reportLink'),
            metricsChart: document.getElementById('metricsChart')
        };

        this.bindEvents();
        Logger.success('✅ UI элементы привязаны');
    }

    bindEvents() {
        this.elements.analyzeBtn.addEventListener('click', () => this.analyze());
        this.elements.codeInput.addEventListener('keydown', (e) => {
            if (e.ctrlKey && e.key === 'Enter') this.analyze();
        });

        // Drag & Drop для ZIP
        ['dragover', 'dragenter'].forEach(event => {
            this.elements.zipInput.addEventListener(event, this.handleDragOver, false);
        });
        ['dragleave', 'drop'].forEach(event => {
            this.elements.zipInput.addEventListener(event, this.handleDragLeave, false);
        });
    }

    handleDragOver(e) {
        e.preventDefault();
        e.currentTarget.style.borderColor = '#4facfe';
    }

    handleDragLeave(e) {
        e.currentTarget.style.borderColor = '#cbd5e0';
    }

    async analyze(retryCount = 0) {
        Logger.info('🔄 Начинаем анализ кода', { retry: retryCount });

        const code = this.elements.codeInput.value.trim();
        const zipFile = this.elements.zipInput.files[0];

        if (!code && !zipFile) {
            Logger.warning('⚠️ Нет данных для анализа');
            this.showError('Введите код или выберите ZIP архив');
            return;
        }

        if (zipFile && zipFile.size > 10 * 1024 * 1024) {
            Logger.warning('⚠️ ZIP слишком большой', { size: zipFile.size });
            this.showError('ZIP файл не должен превышать 10MB');
            return;
        }

        this.setLoadingState(true);

        try {
            const formData = new FormData();
            if (code) formData.append('code', code);
            if (zipFile) formData.append('zip_file', zipFile);

            Logger.info('📤 Отправляем запрос на /api/assess');
            const response = await fetch('/api/assess', {
                method: 'POST',
                body: formData
            });

            if (!response.ok) {
                throw new Error(`HTTP ${response.status}: ${response.statusText}`);
            }

            const data = await response.json();
            Logger.success('✅ Ответ получен', {
                success: data.success,
                final_score: data.data?.final_score
            });

            if (!data.success) {
                throw new Error(data.message || 'Сервер вернул ошибку');
            }

            this.displayResult(data);

        } catch (error) {
            Logger.error('🔴 Ошибка анализа', {
                message: error.message,
                retry: retryCount
            });

            if (retryCount < 2) {
                Logger.info('🔄 Повторяем запрос', { retry: retryCount + 1 });
                setTimeout(() => this.analyze(retryCount + 1), 1000);
                return;
            }

            this.showError(`Ошибка анализа: ${error.message}`);
        } finally {
            this.setLoadingState(false);
        }
    }

    setLoadingState(loading) {
        this.elements.analyzeBtn.disabled = loading;
        this.elements.loading.classList.toggle('hidden', !loading);
        this.elements.analyzeBtn.textContent = loading
            ? '⏳ Анализируем...'
            : '🚀 АНАЛИЗИРОВАТЬ КОД';
    }

    displayResult(data) {
        Logger.info('📊 Отображаем результаты', { final_score: data.data.final_score });

        this.elements.result.classList.remove('hidden');

        this.elements.finalScore.textContent = data.data.final_score.toFixed(2);
        this.elements.reportId.textContent = data.report_id;
        this.elements.reportLink.href = `/api/reports/${data.report_id}`;

        const metrics = data.data.metrics || [];

        this.renderChart(metrics);

        this.elements.metricsList.innerHTML = '';
        metrics.forEach((metric, index) => {
            const card = this.createMetricCard(metric, index);
            this.elements.metricsList.appendChild(card);
        });

        // Дополнительный текст под карточками (краткий анализ)
        const summary = this.buildSummary(metrics, data.data.final_score);
        let summaryBlock = document.getElementById('summaryBlock');
        if (!summaryBlock) {
            summaryBlock = document.createElement('div');
            summaryBlock.id = 'summaryBlock';
            summaryBlock.style.marginTop = '1.5rem';
            summaryBlock.style.fontSize = '0.95rem';
            summaryBlock.style.color = '#475569';
            this.elements.result.appendChild(summaryBlock);
        }
        summaryBlock.innerHTML = summary;

        Logger.success('✅ Результаты отрисованы');
    }

    buildSummary(metrics, finalScore) {
        if (!metrics || !metrics.length) {
            return '<p>Метрики пока не доступны для анализа.</p>';
        }

        const weak = metrics
            .filter(m => typeof m.score === 'number' && m.score < 7)
            .map(m => this.getMetricName(m));
        const strong = metrics
            .filter(m => typeof m.score === 'number' && m.score >= 9)
            .map(m => this.getMetricName(m));

        let html = `
            <p><strong>Общая оценка качества кода:</strong> ${finalScore.toFixed(2)} из 10 💡</p>
            <p>Шкала интерпретации:</p>
            <ul style="margin-left:1.2rem;">
                <li>9–10 — высокий уровень качества кода 🙂</li>
                <li>7–8 — приемлемый уровень, есть точки роста 😌</li>
                <li>ниже 7 — рекомендуется доработать проблемные области ⚠️</li>
            </ul>
        `;

        if (strong.length) {
            html += `<p><strong>Сейчас выглядят особенно сильными:</strong> ${strong.join(', ')} ✅</p>`;
        }
        if (weak.length) {
            html += `<p><strong>Зоны, которые стоит внимательно просмотреть:</strong> ${weak.join(', ')} 🔍</p>`;
        }

        return html;
    }




    createMetricCard(metric, index) {
        const div = document.createElement('div');
        div.className = 'metric-card';

        const name = this.getMetricName(metric);
        const details = this.getMetricDetails(metric);

        div.innerHTML = `
            <div class="metric-name">${name}</div>
            <div class="metric-score">${metric.score.toFixed(1)}</div>
            <div class="metric-weight">вес: ${metric.weight.toFixed(1)}</div>
            ${details ? `<div class="metric-details">${details}</div>` : ''}
        `;
        return div;
    }


    getMetricName(metric) {
        const metricNames = {
            issues: 'Нарушения стиля 🧹',
            max_cc: 'Сложность кода 🧩',
            docs: 'Документация 📚',
            percent: 'Покрытие тестами 📊',
            count: 'Повторяющийся код 📦',
            long_lines: 'Длинные строки 📏'
        };

        for (const [key] of Object.entries(metric)) {
            if (key !== 'score' && key !== 'weight') {
                const k = key.toLowerCase();
                return metricNames[k] || k;
            }
        }
        return 'Неизвестная метрика';
    }


    getMetricDetails(metric) {
        if (metric.issues !== undefined) {
            return `🧹 Обнаружено ${metric.issues} нарушений стиля.`;
        }
        if (metric.max_cc !== undefined) {
            return `🧩 Максимальная цикломатическая сложность: ${metric.max_cc}.`;
        }
        if (metric.docs !== undefined && metric.funcs !== undefined) {
            return `📚 Документировано ${metric.docs} из ${metric.funcs} функций.`;
        }
        if (metric.percent !== undefined) {
            return `📊 Покрытие тестами: ${metric.percent.toFixed(0)}% от кода.`;
        }
        if (metric.count !== undefined) {
            return `📦 Найдено ${metric.count} фрагментов повторяющегося кода.`;
        }
        if (metric.long_lines !== undefined) {
            return `📏 Количество длинных строк: ${metric.long_lines}.`;
        }
        return '';
    }



    renderChart(metrics) {
        const canvas = this.elements.metricsChart;
        const ctx = canvas.getContext('2d');

        if (!metrics || !metrics.length) {
            ctx.clearRect(0, 0, canvas.width, canvas.height);
            return;
        }

        const rect = canvas.getBoundingClientRect();
        const width = rect.width || 600;
        const height = 220;
        const dpr = window.devicePixelRatio || 1;

        canvas.width = width * dpr;
        canvas.height = height * dpr;
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
        ctx.clearRect(0, 0, width, height);

        const padding = { top: 20, right: 20, bottom: 50, left: 50 };
        const innerWidth = width - padding.left - padding.right;
        const innerHeight = height - padding.top - padding.bottom;

        // Ось X и Y
        ctx.strokeStyle = '#cbd5e1';
        ctx.lineWidth = 1;
        ctx.beginPath();
        ctx.moveTo(padding.left, padding.top);
        ctx.lineTo(padding.left, height - padding.bottom);
        ctx.lineTo(width - padding.right, height - padding.bottom);
        ctx.stroke();

        // Деления по оси Y (0–10)
        ctx.fillStyle = '#64748b';
        ctx.font = '11px Arial';
        ctx.textAlign = 'right';
        ctx.textBaseline = 'middle';
        const steps = 5;
        for (let i = 0; i <= steps; i++) {
            const value = (10 / steps) * i;
            const y = height - padding.bottom - (value / 10) * innerHeight;
            ctx.fillText(value.toFixed(0), padding.left - 6, y);
        }

        const count = metrics.length;
        const barWidth = innerWidth / count * 0.5;
        const spacing = innerWidth / count * 0.5;
        const baseFontSize = count <= 5 ? 11 : 9; // чтобы подписи не налезали

        const gradient = ctx.createLinearGradient(0, padding.top, 0, height - padding.bottom);
        gradient.addColorStop(0, '#4facfe');
        gradient.addColorStop(1, '#667eea');

        metrics.forEach((metric, index) => {
            const score = typeof metric.score === 'number' ? metric.score : 0;
            const x = padding.left + index * (barWidth + spacing) + spacing / 2;
            const barHeight = (score / 10) * innerHeight;
            const y = height - padding.bottom - barHeight;

            // Столбец
            ctx.fillStyle = gradient;
            ctx.beginPath();
            const r = 6;
            const w = barWidth;
            const h = barHeight;
            const radius = Math.min(r, w / 2, h);

            ctx.moveTo(x, y + h);
            ctx.lineTo(x, y + radius);
            ctx.quadraticCurveTo(x, y, x + radius, y);
            ctx.lineTo(x + w - radius, y);
            ctx.quadraticCurveTo(x + w, y, x + w, y + radius);
            ctx.lineTo(x + w, y + h);
            ctx.closePath();
            ctx.fill();

            // Число над столбцом
            ctx.fillStyle = '#0f172a';
            ctx.font = '11px Arial';
            ctx.textAlign = 'center';
            ctx.textBaseline = 'bottom';
            ctx.fillText(score.toFixed(1), x + w / 2, y - 2);

            // Короткое русское название под осью X
            const fullName = this.getMetricName(metric);        // «Нарушения стиля 🧹»
            const shortName = fullName.split(' ')[0];           // «Нарушения»
            ctx.fillStyle = '#475569';
            ctx.font = `${baseFontSize}px Arial`;
            ctx.textBaseline = 'top';
            ctx.fillText(shortName, x + w / 2, height - padding.bottom + 8);
        });
        Logger.success('📈 График метрик отрисован', { count: metrics.length });
    }

    hideAll() {
        this.elements.result.classList.add('hidden');
        this.elements.error.classList.add('hidden');
    }

    showError(message) {
        this.elements.error.textContent = message;
        this.elements.error.classList.remove('hidden');
        Logger.warning('❌ Показываем ошибку пользователю', { message });
    }
}

// 🟢 ИНИЦИАЛИЗАЦИЯ
document.addEventListener('DOMContentLoaded', () => {
    Logger.info('📄 DOM загружен');
    new CodeAnalyzer();
});
