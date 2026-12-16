/* =========================================================
   Inbox Sweep pages: store link, UTM + version pass-through,
   report sign-up form and uninstall reasons.
   Needs the Supabase client (`sb`) created in the page.
   ========================================================= */
(() => {
    'use strict';

    // ---- Chrome Web Store link (live since 10 Dec 2026). UTM tags show up in the store's GA4. ----
    // While empty, every page shows "Coming soon to the Chrome Web Store"
    // and hides the Add to Chrome button and the Reinstall link.
    const CHROME_STORE_LINK = 'https://chromewebstore.google.com/detail/inbox-sweep-by-klarityops/acgcaolfkinlkmflkneenddbcmimmhib?utm_source=klarityops.com&utm_medium=website';
    const ACCESS_FORM_LINK = '/inbox-sweep/report?access=1';

    // Values the extension adds to its links. Kept for the browser session
    // so they survive a click from the product page to the report page.
    const PARAM_KEYS = ['utm_source', 'utm_medium', 'v'];
    const ATTRIBUTION_KEYS = ['utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'referrer', 'first_landing'];

    // Column length limits, matching the checks on the Supabase tables.
    const MAX = { email: 320, firstName: 120, company: 200, details: 4000, url: 2000, userAgent: 1000, param: 200 };

    const $ = (id) => document.getElementById(id);
    const clip = (value, max) => (value || '').trim().slice(0, max) || null;
    const refreshIcons = () => window.lucide?.createIcons();
    const show = (el, visible = true) => { el.hidden = !visible; };

    /** Runs a Supabase call and reports only whether it worked. */
    async function save(label, request) {
        try {
            const { error } = await request();
            if (!error) return true;
            console.error(`${label} failed:`, error);
        } catch (err) {
            console.error(`${label} threw:`, err);
        }
        return false;
    }

    function readParams() {
        const query = new URLSearchParams(window.location.search);
        const values = {};
        for (const key of PARAM_KEYS) {
            let value = query.get(key);
            try {
                if (value) sessionStorage.setItem(`is_${key}`, value);
                else value = sessionStorage.getItem(`is_${key}`);
            } catch { /* private mode: the URL value is still used */ }
            values[key] = (value || '').slice(0, MAX.param);
        }
        return values;
    }

    function applyParams(values) {
        document.querySelectorAll('input[type="hidden"][data-param]').forEach((input) => {
            input.value = values[input.dataset.param] || '';
        });
        document.querySelectorAll('a[data-keep-params]').forEach((link) => {
            const url = new URL(link.getAttribute('href'), window.location.origin);
            for (const key of PARAM_KEYS) {
                if (values[key] && !url.searchParams.has(key)) url.searchParams.set(key, values[key]);
            }
            link.setAttribute('href', url.pathname + url.search + url.hash);
        });
    }

    function applyStoreLink() {
        document.querySelectorAll('[data-store-link]').forEach((link) => {
            if (CHROME_STORE_LINK) link.href = ACCESS_FORM_LINK;
            show(link, Boolean(CHROME_STORE_LINK));
        });
        document.querySelectorAll('[data-store-soon]').forEach((el) => show(el, !CHROME_STORE_LINK));
    }

    // Where the visitor came from, as captured by getAttribution() in the page head.
    function attribution() {
        const all = typeof getAttribution === 'function' ? getAttribution() : {};
        const out = {};
        for (const key of ATTRIBUTION_KEYS) {
            const long = key === 'referrer' || key === 'first_landing';
            out[key] = clip(all[key], long ? MAX.url : MAX.param);
        }
        return out;
    }

    // ---- Weekly report sign-up (/inbox-sweep/report) ----
    function initReportForm() {
        const form = $('is-report-form');
        if (!form) return;
        const accessMode = new URLSearchParams(window.location.search).get('access') === '1';
        const button = $('is-report-submit');
        const buttonLabel = $('is-report-submit-label');
        const error = $('is-report-err');
        const done = $('is-report-done');
        const titleLead = $('is-report-title-lead');
        const titleHighlight = $('is-report-title-highlight');
        const intro = $('is-report-intro');
        const note = $('is-report-note-copy');
        const doneTitle = $('is-report-done-title');
        const installLink = $('is-access-install-link');
        let originalButtonLabel = buttonLabel.textContent;
        let failures = 0;

        if (accessMode) {
            document.title = 'Get Inbox Sweep access | KlarityOps';
            titleLead.textContent = 'Get access to';
            titleHighlight.textContent = 'Inbox Sweep';
            intro.textContent = 'Tell us who you are to get the install link. Inbox Sweep needs Chrome on a computer.';
            originalButtonLabel = 'Get the install link';
            buttonLabel.textContent = originalButtonLabel;
            note.textContent = 'We use these details to give you access and to understand who uses Inbox Sweep. We email you follow ups only if you tick the box.';
            form.querySelectorAll('[data-access-only]').forEach((el) => show(el));
            ['first_name', 'company', 'team_size', 'role'].forEach((name) => {
                form.elements[name].required = true;
                form.elements[name].closest('.fg').querySelector('.opt')?.remove();
            });
        }

        const showDone = () => {
            if (accessMode) {
                doneTitle.textContent = 'Your install link is ready.';
                installLink.href = CHROME_STORE_LINK;
                show(installLink, Boolean(CHROME_STORE_LINK));
            } else {
                doneTitle.textContent = "You're in. We'll email you when the first report is ready.";
            }
            show(form, false);
            show(done);
            done.focus();
            refreshIcons();
        };

        form.addEventListener('submit', async (event) => {
            event.preventDefault();
            if (button.disabled || !form.reportValidity()) return;
            const fields = form.elements;
            if (fields.hp_check.value) { showDone(); return; } // spam trap: nothing is saved

            button.disabled = true;
            buttonLabel.textContent = 'Saving…';
            show(error, false);

            const contact = {
                email: clip(fields.email.value, MAX.email).toLowerCase(),
                first_name: clip(fields.first_name.value, MAX.firstName),
                company: clip(fields.company.value, MAX.company),
                team_size: fields.team_size.value || null
            };

            if (accessMode) {
                const lead = {
                    ...contact,
                    role: fields.role.value || null,
                    marketing_consent: fields.marketing_consent.checked,
                    ...attribution()
                };
                // A blocked or down database must not block the install: after a second failure, show the link.
                if (await save('Access request', () => sb.from('inbox_sweep_access_requests').insert(lead)) || ++failures >= 2) { showDone(); return; }
            } else {
                const row = {
                    ...contact,
                    utm_source: fields.utm_source.value || null,
                    utm_medium: fields.utm_medium.value || null,
                    v: fields.v.value || null,
                    page_url: clip(window.location.href, MAX.url),
                    referrer: clip(document.referrer, MAX.url),
                    user_agent: clip(navigator.userAgent, MAX.userAgent)
                };
                if (await save('Sign-up', () => sb.from('inbox_sweep_signups').insert(row))) { showDone(); return; }
            }

            button.disabled = false;
            buttonLabel.textContent = originalButtonLabel;
            refreshIcons();
            show(error);
        });
    }

    // ---- Uninstall reasons (/inbox-sweep/bye) ----
    function initUninstallPage() {
        const group = $('is-reasons');
        if (!group) return;
        const buttons = [...group.querySelectorAll('.is-reason')];
        const error = $('is-bye-err');
        let rowId = null; // set once a reason is saved; the optional details attach to this row

        const setPicked = (button, picked) => {
            buttons.forEach((b) => { b.disabled = picked; });
            button.classList.toggle('is-picked', picked);
            button.setAttribute('aria-pressed', String(picked));
        };

        buttons.forEach((button) => button.addEventListener('click', async () => {
            if (rowId) return;
            setPicked(button, true);
            show(error, false);
            const id = crypto.randomUUID();
            const saved = await save('Reason', () => sb.from('inbox_sweep_uninstalls').insert({
                id,
                reason: button.dataset.reason,
                v: $('is-bye-v').value || null,
                user_agent: clip(navigator.userAgent, MAX.userAgent)
            }));
            if (!saved) { setPicked(button, false); show(error); return; }
            rowId = id;
            show($('is-noted'));
            show($('is-more'));
            refreshIcons();
        }));

        const form = $('is-more-form');
        const sendButton = $('is-more-submit');
        const formError = $('is-more-err');
        const showSent = () => { show(form, false); show($('is-more-done')); };

        form.addEventListener('submit', async (event) => {
            event.preventDefault();
            if (!rowId || sendButton.disabled || !form.reportValidity()) return;
            const details = clip(form.elements.details.value, MAX.details);
            const email = clip(form.elements.email.value, MAX.email);
            if (!details && !email) { showSent(); return; }

            sendButton.disabled = true;
            sendButton.textContent = 'Sending…';
            show(formError, false);
            const saved = await save('Details', () => sb.rpc('inbox_sweep_uninstall_add_details', {
                p_id: rowId, p_details: details, p_email: email ? email.toLowerCase() : null
            }));
            if (saved) { showSent(); return; }

            sendButton.disabled = false;
            sendButton.textContent = 'Send';
            show(formError);
        });
    }

    applyParams(readParams());
    applyStoreLink();
    initReportForm();
    initUninstallPage();
})();
