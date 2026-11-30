/* Free tools: everything runs in the browser. Nothing here is sent to a server.
   Answers are kept in localStorage on the visitor's own device so a refresh does not wipe them. */
(function () {
    const $ = (s, r) => (r || document).querySelector(s);
    const $$ = (s, r) => [...(r || document).querySelectorAll(s)];
    const store = {
        get(k, d) { try { const v = JSON.parse(localStorage.getItem(k)); return v == null ? d : v; } catch (e) { return d; } },
        set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { /* private mode */ } },
        del(k) { try { localStorage.removeItem(k); } catch (e) { /* private mode */ } }
    };
    const esc = (s) => String(s == null ? '' : s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
    const num = (v) => { const n = parseFloat(String(v).replace(/,/g, '')); return isFinite(n) ? n : null; };
    const fmt = (n) => Math.round(n).toLocaleString('en-US');
    $$('[data-print]').forEach((b) => b.addEventListener('click', () => window.print()));

    /* ---------------- Yes / no checks ---------------- */
    $$('.tq').forEach((root) => {
        const key = 'ko_tool_' + root.dataset.key, bad = root.dataset.bad || 'yes';
        const items = $$('.tq-list > li', root), out = $('.tq-out', root), prog = $('.tq-prog', root);
        let ans = store.get(key, {});
        items.forEach((li, i) => {
            const q = li.textContent.trim();
            li.innerHTML = `<span class="tq-n">${i + 1}</span><span class="tq-t">${esc(q)}</span><span class="tq-yn" role="group" aria-label="${esc(q)}"><button type="button" data-v="yes" aria-pressed="false">Yes</button><button type="button" data-v="no" aria-pressed="false">No</button></span>`;
            li.addEventListener('click', (e) => {
                const b = e.target.closest('button[data-v]');
                if (!b) return;
                ans[i] = b.dataset.v; store.set(key, ans); render();
            });
        });
        function render() {
            let done = 0, yes = 0; const areas = new Set();
            items.forEach((li, i) => {
                const v = ans[i];
                $$('button', li).forEach((b) => b.setAttribute('aria-pressed', b.dataset.v === v ? 'true' : 'false'));
                li.classList.toggle('done', !!v);
                if (v) done++;
                if (v === 'yes') yes++;
                if (v === bad) areas.add(li.dataset.area);
            });
            prog.textContent = `${done} of ${items.length} answered`;
            const all = done === items.length;
            out.hidden = !all;
            if (!all) return;
            $('.tq-score b', out).textContent = yes;
            $$('.tq-band', out).forEach((b) => { b.hidden = !(yes >= +b.dataset.min && yes <= +b.dataset.max); });
            let shown = 0;
            $$('.tq-fix', out).forEach((f) => { f.hidden = !areas.has(f.dataset.area); if (!f.hidden) shown++; });
            const fx = $('.tq-fixes', out); if (fx) fx.hidden = !shown;
        }
        $('.tq-reset', root).addEventListener('click', () => { ans = {}; store.del(key); render(); root.scrollIntoView({ block: 'start', behavior: 'smooth' }); });
        render();
    });

    /* ---------------- Weekly scorecard ---------------- */
    $$('.sc').forEach((root) => {
        const key = 'ko_tool_scorecard', body = $('.sc-rows', root), sum = $('.sc-sum', root);
        const EXAMPLE = [
            { n: 'Orders shipped on time (%)', o: 'Ops lead', g: 'min', t: '95', a: '96' },
            { n: 'Tasks past due', o: 'Project lead', g: 'max', t: '5', a: '9' },
            { n: 'Support tickets that reached the founder', o: 'CX lead', g: 'max', t: '0', a: '2' },
            { n: 'Launch tasks on track (%)', o: 'Marketing lead', g: 'min', t: '90', a: '86' },
            { n: 'SKUs with under 2 weeks of stock', o: 'Ops lead', g: 'max', t: '0', a: '0' }
        ];
        let rows = store.get(key, null), example = !rows;
        if (!rows) rows = EXAMPLE.map((r) => Object.assign({}, r));
        function status(r) {
            const t = num(r.t), a = num(r.a);
            if (t === null || a === null) return ['none', 'No number yet'];
            if (r.g === 'min') return a >= t ? ['g', 'Green'] : a >= t * 0.9 ? ['a', 'Amber'] : ['r', 'Red'];
            return a <= t ? ['g', 'Green'] : (t > 0 && a <= t * 1.1) ? ['a', 'Amber'] : ['r', 'Red'];
        }
        function paint() {
            const c = { g: 0, a: 0, r: 0, none: 0 };
            $$('.sc-row', body).forEach((el, i) => {
                const [k, label] = status(rows[i]); c[k]++;
                const s = $('.sc-st', el); s.className = 'sc-st ' + k; s.textContent = label;
            });
            const reds = rows.filter((r) => status(r)[0] === 'r').map((r) => r.n).filter(Boolean);
            sum.innerHTML = `<b>${c.g} green, ${c.a} amber, ${c.r} red.</b> ` + (c.r ? `Your weekly meeting covers the reds only: ${esc(reds.join(', '))}.` : (c.g + c.a) ? 'No reds this week. Keep the meeting short.' : 'Add this week’s numbers to see the status.');
            $('.sc-ex', root).hidden = !example;
        }
        function draw() {
            body.innerHTML = rows.map((r, i) => `<div class="sc-row" data-i="${i}">
                <label><span>Number</span><input type="text" data-f="n" value="${esc(r.n)}" placeholder="What you measure"></label>
                <label><span>Owner</span><input type="text" data-f="o" value="${esc(r.o)}" placeholder="One name"></label>
                <label><span>Goal</span><select data-f="g"><option value="min"${r.g === 'min' ? ' selected' : ''}>At least</option><option value="max"${r.g === 'max' ? ' selected' : ''}>At most</option></select></label>
                <label><span>Target</span><input type="text" inputmode="decimal" data-f="t" value="${esc(r.t)}" placeholder="0"></label>
                <label><span>This week</span><input type="text" inputmode="decimal" data-f="a" value="${esc(r.a)}" placeholder="0"></label>
                <span class="sc-st none">No number yet</span>
                <button type="button" class="sc-del" aria-label="Remove this number">Remove</button>
            </div>`).join('');
            paint();
        }
        const save = () => { example = false; store.set(key, rows); };
        body.addEventListener('input', (e) => {
            const f = e.target.dataset.f, el = e.target.closest('.sc-row');
            if (!f || !el) return;
            rows[+el.dataset.i][f] = e.target.value; save(); paint();
        });
        body.addEventListener('click', (e) => {
            if (!e.target.closest('.sc-del')) return;
            rows.splice(+e.target.closest('.sc-row').dataset.i, 1); save(); draw();
        });
        $('.sc-add', root).addEventListener('click', () => { rows.push({ n: '', o: '', g: 'min', t: '', a: '' }); save(); draw(); $$('.sc-row input[data-f="n"]', body).pop().focus(); });
        $('.sc-clear', root).addEventListener('click', () => { rows = [{ n: '', o: '', g: 'min', t: '', a: '' }]; save(); draw(); });
        $('.sc-csv', root).addEventListener('click', () => {
            const q = (s) => '"' + String(s == null ? '' : s).replace(/"/g, '""') + '"';
            const lines = [['Number', 'Owner', 'Goal', 'Target', 'This week', 'Status'].map(q).join(',')]
                .concat(rows.map((r) => [r.n, r.o, r.g === 'min' ? 'At least' : 'At most', r.t, r.a, status(r)[1]].map(q).join(',')));
            const a = document.createElement('a');
            a.href = URL.createObjectURL(new Blob([lines.join('\r\n')], { type: 'text/csv;charset=utf-8' }));
            a.download = 'weekly-founder-scorecard.csv';
            document.body.appendChild(a); a.click(); a.remove();
            setTimeout(() => URL.revokeObjectURL(a.href), 2000);
        });
        draw();
    });

    /* ---------------- Priorities bridge ---------------- */
    $$('.pb').forEach((root) => {
        const key = 'ko_tool_bridge', inputs = $$('[data-b]', root), view = $('.pb-view', root), checks = $('.pb-checks', root);
        const d = store.get(key, {});
        inputs.forEach((el) => { if (d[el.dataset.b]) el.value = d[el.dataset.b]; });
        function render() {
            inputs.forEach((el) => { d[el.dataset.b] = el.value.trim(); });
            const acts = [1, 2, 3].map((i) => ({ a: d['a' + i], o: d['o' + i] })).filter((x) => x.a);
            const blank = '<i>Not written yet</i>';
            view.innerHTML = `
                <div class="pb-step"><small>This quarter</small><b>${d.q ? esc(d.q) : blank}</b>${d.qm ? `<span>Done when: ${esc(d.qm)}</span>` : ''}</div>
                <div class="pb-arrow" aria-hidden="true"></div>
                <div class="pb-step"><small>This month</small><b>${d.m ? esc(d.m) : blank}</b></div>
                <div class="pb-arrow" aria-hidden="true"></div>
                <div class="pb-step"><small>This week</small>${acts.length ? `<ol>${acts.map((x) => `<li>${esc(x.a)}<em>${x.o ? esc(x.o) : 'No owner'}</em></li>`).join('')}</ol>` : `<b>${blank}</b>`}</div>`;
            const rules = [
                [!!d.q && !!d.qm, 'The quarter goal has a clear “done when”.'],
                [!!d.m, 'This month has one milestone, not a list.'],
                [acts.length > 0 && acts.length <= 3, 'This week has three actions or fewer.'],
                [acts.length > 0 && acts.every((x) => x.o), 'Every action has one named owner.']
            ];
            checks.innerHTML = rules.map(([ok, t]) => `<li class="${ok ? 'ok' : 'no'}">${t}</li>`).join('');
        }
        root.addEventListener('input', () => { render(); store.set(key, d); });
        $('.pb-clear', root).addEventListener('click', () => { inputs.forEach((el) => { el.value = ''; }); render(); store.del(key); });
        render();
    });

    /* ---------------- Meeting cost calculator ---------------- */
    $$('.mc').forEach((root) => {
        const f = (n) => num($(`[data-m="${n}"]`, root).value) || 0;
        function render() {
            const people = f('people'), mins = f('mins'), perWeek = f('per'), rate = f('rate'), weeks = f('weeks');
            const hrsWeek = people * mins / 60 * perWeek, hrsYear = hrsWeek * weeks;
            $('[data-o="week"]', root).textContent = (Math.round(hrsWeek * 10) / 10).toLocaleString('en-US');
            $('[data-o="year"]', root).textContent = fmt(hrsYear);
            $('[data-o="cost"]', root).textContent = '$' + fmt(hrsYear * rate);
            $('[data-o="days"]', root).textContent = fmt(hrsYear / 8);
        }
        root.addEventListener('input', render);
        render();
    });
})();
