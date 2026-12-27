/* Progressive enhancement: HTML forms still work when JavaScript is disabled. */
(() => {
  const make = (tag, text, className) => {
    const node = document.createElement(tag);
    if (text !== undefined) node.textContent = text;
    if (className) node.className = className;
    return node;
  };
  const dateLabel = (iso) => iso ? iso.slice(0, 10).split('-').reverse().join('.') : '-';
  const money = new Intl.NumberFormat('en-US', { maximumFractionDigits: 0 });
  const score = (value) => {
    if (value === null) return make('span', 'Rapor yok', 'text-muted');
    const number = Number(value);
    const color = number >= 8.5 ? 'success' : number >= 7 ? 'warning' : 'danger';
    return make('span', number.toFixed(2), `badge-puan text-${color}`);
  };
  const readResponse = async (response) => {
    const body = await response.json();
    if (!response.ok) throw new Error(body.error?.message || 'İşlem tamamlanamadı.');
    return body;
  };

  const filters = document.querySelector('[data-api-player-filters]');
  if (filters) {
    const tbody = document.querySelector('[data-api-players-body]');
    const feedback = document.querySelector('[data-api-players-feedback]');
    const count = document.querySelector('[data-api-player-count]');
    let pending;
    filters.addEventListener('submit', async (event) => {
      event.preventDefault();
      pending?.abort();
      const controller = new AbortController();
      pending = controller;
      const submit = filters.querySelector('[type="submit"]');
      submit.disabled = true;
      tbody.setAttribute('aria-busy', 'true');
      feedback.hidden = true;
      const params = new URLSearchParams(new FormData(filters));
      try {
        const body = await readResponse(await fetch(`${filters.dataset.apiUrl}?${params}`, {
          credentials: 'same-origin', signal: controller.signal, headers: { Accept: 'application/json' }
        }));
        const rows = document.createDocumentFragment();
        body.data.forEach((player, index) => {
          const row = make('tr');
          const name = make('a', `${player.Ad} ${player.Soyad}`, 'text-decoration-none fw-bold');
          name.href = filters.dataset.playerUrl.replace(/0$/, String(player.oyuncu_id));
          const position = make('span', player.Mevki_Adi, 'badge bg-warning text-dark');
          const detail = make('a', 'Detay', 'btn btn-sm btn-success');
          detail.href = name.href;
          const cells = [index + 1, name, position, player.Yas, player.Takim_Adi,
            player.Piyasa_Degeri === null ? '-' : money.format(Number(player.Piyasa_Degeri)),
            dateLabel(player.Sozlesme_Bitis), score(player.Genel_Not), detail];
          cells.forEach((value, cellIndex) => {
            const cell = make('td');
            if (value instanceof Node) cell.append(value);
            else cell.textContent = value === null ? '-' : String(value);
            if (cellIndex === 5) cell.className = 'fw-bold text-warning';
            row.append(cell);
          });
          rows.append(row);
        });
        if (!body.data.length) {
          const cell = make('td', 'Seçtiğiniz filtrelere uygun oyuncu bulunamadı.', 'text-muted text-center py-4');
          cell.colSpan = 9;
          const row = make('tr');
          row.append(cell);
          rows.append(row);
        }
        tbody.replaceChildren(rows);
        count.textContent = String(body.count);
        history.replaceState(null, '', `${filters.action}?${params}`);
      } catch (error) {
        if (error.name !== 'AbortError') {
          feedback.textContent = error.message || 'Oyuncular alınamadı. Tekrar deneyin.';
          feedback.hidden = false;
        }
      } finally {
        if (pending === controller) {
          submit.disabled = false;
          tbody.removeAttribute('aria-busy');
        }
      }
    });
  }

  const report = document.querySelector('[data-api-report]');
  if (report) {
    const feedback = document.querySelector('[data-api-report-feedback]');
    report.addEventListener('submit', async (event) => {
      event.preventDefault();
      const submit = report.querySelector('[type="submit"]');
      const values = new FormData(report);
      submit.disabled = true;
      feedback.hidden = true;
      try {
        const payload = Object.fromEntries(['scout_id', 'oyuncu_id', 'puan', 'teknik_yorum', 'mental_yorum']
          .map((key) => [key, values.get(key)]));
        const body = await readResponse(await fetch(report.dataset.apiUrl, {
          method: 'POST', credentials: 'same-origin',
          headers: { 'Content-Type': 'application/json', Accept: 'application/json', 'X-CSRF-Token': values.get('csrf_token') },
          body: JSON.stringify(payload)
        }));
        feedback.className = 'alert alert-success';
        feedback.textContent = `${body.message} Yeni genel not: ${Number(body.data.genel_not).toFixed(2)}. `;
        const link = make('a', 'Oyuncu profilini aç');
        link.href = report.dataset.playerUrl.replace(/0$/, String(body.data.oyuncu_id));
        feedback.append(link);
        report.reset();
      } catch (error) {
        feedback.className = 'alert alert-danger';
        feedback.textContent = error.message || 'Rapor kaydedilemedi. Tekrar deneyin.';
      } finally {
        feedback.hidden = false;
        submit.disabled = false;
      }
    });
  }

  document.querySelectorAll('[data-api-target]').forEach((form) => {
    form.addEventListener('submit', async (event) => {
      if (event.defaultPrevented) return;
      event.preventDefault();
      const feedback = document.querySelector('[data-api-target-feedback]');
      const button = form.querySelector('[type="submit"]');
      const values = new FormData(form);
      const method = form.dataset.method;
      const headers = { Accept: 'application/json', 'X-CSRF-Token': values.get('csrf_token') };
      const options = { method, credentials: 'same-origin', headers };
      if (method !== 'DELETE') {
        const payload = Object.fromEntries([...values.entries()].filter(([key]) => key !== 'csrf_token'));
        headers['Content-Type'] = 'application/json';
        options.body = JSON.stringify(payload);
      }
      button.disabled = true;
      feedback.hidden = true;
      try {
        await readResponse(await fetch(form.dataset.apiUrl, options));
        window.location.assign(form.dataset.successUrl);
      } catch (error) {
        feedback.textContent = error.message || 'Transfer işlemi tamamlanamadı.';
        feedback.hidden = false;
        feedback.scrollIntoView({ block: 'center', behavior: 'smooth' });
        button.disabled = false;
      }
    });
  });
})();
