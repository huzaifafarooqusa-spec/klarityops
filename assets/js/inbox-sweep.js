/* =========================================================
   Inbox Sweep pages: store link, UTM + version pass-through,
   report sign-up form and uninstall reasons.
   Needs the Supabase client (`sb`) from the page.
   ========================================================= */
(function () {
    'use strict';

    // ---- Paste the Chrome Web Store link here once Google approves. ----
    // While empty, every page shows "Coming soon to the Chrome Web Store"
    // and hides the Add to Chrome button and the Reinstall link.
    var CHROME_STORE_LINK = '';

    // ---- 1. Keep utm_source, utm_medium and v from the URL ----
    var KEYS = ['utm_source', 'utm_medium', 'v'];
    var params = new URLSearchParams(window.location.search);
    var vals = {};
    KEYS.forEach(function (k) {
        var val = params.get(k);
        try {
            if (val) sessionStorage.setItem('is_' + k, val);
            else val = sessionStorage.getItem('is_' + k);
        } catch (e) { /* private mode: URL value only */ }
        vals[k] = val ? String(val).slice(0, 200) : '';
    });

    document.querySelectorAll('input[type="hidden"][data-param]').forEach(function (el) {
        el.value = vals[el.getAttribute('data-param')] || '';
    });

    // Internal links keep the same values, so a visitor who goes from the
    // product page to the report page is still counted as from the extension.
    document.querySelectorAll('a[data-keep-params]').forEach(function (a) {
        var u = new URL(a.getAttribute('href'), window.location.origin);
        KEYS.forEach(function (k) { if (vals[k] && !u.searchParams.has(k)) u.searchParams.set(k, vals[k]); });
        a.setAttribute('href', u.pathname + u.search + u.hash);
    });

    // ---- 2. Chrome Web Store link or "Coming soon" ----
    document.querySelectorAll('[data-store-link]').forEach(function (el) {
        if (CHROME_STORE_LINK) { el.href = CHROME_STORE_LINK; el.hidden = false; }
        else { el.hidden = true; }
    });
    document.querySelectorAll('[data-store-soon]').forEach(function (el) { el.hidden = !!CHROME_STORE_LINK; });

    function clip(s, n) { s = (s || '').trim(); return s ? s.slice(0, n) : null; }
    function icons() { if (window.lucide) window.lucide.createIcons(); }
    function db() { return (typeof sb !== 'undefined') ? sb : null; }

    // ---- 3. Weekly report sign-up (/inbox-sweep/report) ----
    var rf = document.getElementById('is-report-form');
    if (rf) {
        var rBtn = document.getElementById('is-report-submit');
        var rErr = document.getElementById('is-report-err');
        var rDone = document.getElementById('is-report-done');
        var rLabel = rBtn.innerHTML;
        var showDone = function () { rf.hidden = true; rDone.hidden = false; rDone.focus(); icons(); };

        rf.addEventListener('submit', async function (e) {
            e.preventDefault();
            if (!rf.reportValidity()) return;
            if (rf.elements.website.value) { showDone(); return; } // spam trap

            rBtn.disabled = true; rBtn.textContent = 'Saving…'; rErr.hidden = true;
            var row = {
                email: clip(rf.elements.email.value, 320).toLowerCase(),
                first_name: clip(rf.elements.first_name.value, 120),
                company: clip(rf.elements.company.value, 200),
                team_size: rf.elements.team_size.value || null,
                utm_source: rf.elements.utm_source.value || null,
                utm_medium: rf.elements.utm_medium.value || null,
                v: rf.elements.v.value || null,
                page_url: window.location.href.slice(0, 2000),
                referrer: document.referrer ? document.referrer.slice(0, 2000) : null,
                user_agent: navigator.userAgent.slice(0, 1000)
            };
            var ok = false;
            try {
                var res = await db().from('inbox_sweep_signups').insert(row);
                if (res.error) console.error('Sign-up failed:', res.error); else ok = true;
            } catch (x) { console.error('Sign-up threw:', x); }

            if (ok) { showDone(); return; }
            rBtn.disabled = false; rBtn.innerHTML = rLabel; icons(); rErr.hidden = false;
        });
    }

    // ---- 4. Uninstall reasons (/inbox-sweep/bye) ----
    var reasons = document.getElementById('is-reasons');
    if (reasons) {
        var buttons = Array.prototype.slice.call(reasons.querySelectorAll('.is-reason'));
        var noted = document.getElementById('is-noted');
        var more = document.getElementById('is-more');
        var bErr = document.getElementById('is-bye-err');
        var vField = document.getElementById('is-bye-v');
        var rowId = null;

        var uuid = function () {
            if (window.crypto && crypto.randomUUID) return crypto.randomUUID();
            return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, function (c) {
                var r = crypto.getRandomValues(new Uint8Array(1))[0] % 16;
                return (c === 'x' ? r : (r & 0x3 | 0x8)).toString(16);
            });
        };

        buttons.forEach(function (b) {
            b.addEventListener('click', async function () {
                if (rowId) return;
                buttons.forEach(function (x) { x.disabled = true; });
                b.classList.add('is-picked'); b.setAttribute('aria-pressed', 'true');
                bErr.hidden = true;
                var id = uuid();
                var ok = false;
                try {
                    var res = await db().from('inbox_sweep_uninstalls').insert({
                        id: id,
                        reason: b.getAttribute('data-reason'),
                        v: vField.value || null,
                        user_agent: navigator.userAgent.slice(0, 1000)
                    });
                    if (res.error) console.error('Reason failed:', res.error); else ok = true;
                } catch (x) { console.error('Reason threw:', x); }

                if (!ok) {
                    buttons.forEach(function (x) { x.disabled = false; });
                    b.classList.remove('is-picked'); b.removeAttribute('aria-pressed');
                    bErr.hidden = false;
                    return;
                }
                rowId = id;
                noted.hidden = false;
                more.hidden = false;
                icons();
            });
        });

        var mf = document.getElementById('is-more-form');
        mf.addEventListener('submit', async function (e) {
            e.preventDefault();
            if (!mf.reportValidity() || !rowId) return;
            var mBtn = document.getElementById('is-more-submit');
            var mErr = document.getElementById('is-more-err');
            var details = clip(mf.elements.details.value, 4000);
            var email = clip(mf.elements.email.value, 320);
            if (!details && !email) { mf.hidden = true; document.getElementById('is-more-done').hidden = false; return; }

            mBtn.disabled = true; mBtn.textContent = 'Sending…'; mErr.hidden = true;
            var ok = false;
            try {
                var res = await db().rpc('inbox_sweep_uninstall_add_details', {
                    p_id: rowId, p_details: details, p_email: email ? email.toLowerCase() : null
                });
                if (res.error) console.error('Details failed:', res.error); else ok = true;
            } catch (x) { console.error('Details threw:', x); }

            if (ok) { mf.hidden = true; document.getElementById('is-more-done').hidden = false; icons(); return; }
            mBtn.disabled = false; mBtn.textContent = 'Send'; mErr.hidden = false;
        });
    }
})();
