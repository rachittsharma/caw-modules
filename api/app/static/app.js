// LinkPulse Application Logic
let allLinks = [];

document.addEventListener('DOMContentLoaded', () => {
  fetchLinks();

  const shortenForm = document.getElementById('shortenForm');
  if (shortenForm) {
    shortenForm.addEventListener('submit', handleCreateLink);
  }
});

async function fetchLinks() {
  try {
    const res = await fetch('/links');
    if (!res.ok) throw new Error('Failed to fetch links');
    allLinks = await res.json();
    renderLinks(allLinks);
    updateStats(allLinks);
  } catch (err) {
    console.error('Error fetching links:', err);
    showToast('❌ Error loading link library', true);
  }
}

function renderLinks(links) {
  const tbody = document.getElementById('linksTableBody');
  if (!tbody) return;

  if (links.length === 0) {
    tbody.innerHTML = `
      <tr>
        <td colspan="5" style="text-align: center; color: var(--text-muted); padding: 2.5rem;">
          No short links found. Create your first shortened URL above!
        </td>
      </tr>`;
    return;
  }

  tbody.innerHTML = links.map(link => `
    <tr>
      <td><span class="link-code">/${escapeHtml(link.code)}</span></td>
      <td>
        <a href="${escapeHtml(link.short_url)}" target="_blank" style="color: var(--accent-primary); font-weight: 500;">
          ${escapeHtml(link.short_url)}
        </a>
      </td>
      <td>
        <div class="long-url-cell" title="${escapeHtml(link.long_url)}">
          ${escapeHtml(link.long_url)}
        </div>
      </td>
      <td style="color: var(--text-muted); font-size: 0.85rem;">
        ${new Date(link.created_at).toLocaleDateString()}
      </td>
      <td>
        <div class="action-btns">
          <button class="btn btn-secondary" onclick="copyToClipboard('${escapeHtml(link.short_url)}')">📋 Copy</button>
          <button class="btn btn-secondary" onclick="showAnalytics(${link.id})">📊 Stats</button>
          <button class="btn btn-secondary" onclick="showQrModal(${link.id})">📱 QR</button>
          <button class="btn btn-danger" onclick="deleteLink(${link.id})">🗑️</button>
        </div>
      </td>
    </tr>
  `).join('');
}

function updateStats(links) {
  const totalLinksElem = document.getElementById('statTotalLinks');
  if (totalLinksElem) totalLinksElem.textContent = links.length;
}

async function handleCreateLink(e) {
  e.preventDefault();
  const longUrl = document.getElementById('longUrl').value;
  const customCode = document.getElementById('customCode').value;
  const expiresAt = document.getElementById('expiresAt').value;

  const payload = {
    long_url: longUrl
  };
  if (customCode && customCode.trim()) payload.custom_code = customCode.trim();
  if (expiresAt) payload.expires_at = new Date(expiresAt).toISOString();

  try {
    const res = await fetch('/links', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });

    if (res.status === 409) {
      const err = await res.json();
      showToast(`⚠️ ${err.detail || 'Custom short code is already taken'}`, true);
      return;
    }

    if (!res.ok) {
      const err = await res.json();
      showToast(`❌ ${err.detail || 'Failed to create short link'}`, true);
      return;
    }

    const newLink = await res.json();
    showToast(`✨ Short link created: ${newLink.short_url}`);
    document.getElementById('shortenForm').reset();
    fetchLinks();
  } catch (err) {
    console.error('Error creating link:', err);
    showToast('❌ Network error while creating link', true);
  }
}

async function deleteLink(linkId) {
  if (!confirm('Are you sure you want to delete this shortened link?')) return;
  try {
    const res = await fetch(`/links/${linkId}`, { method: 'DELETE' });
    if (res.ok) {
      showToast('🗑️ Link deleted successfully');
      fetchLinks();
    } else {
      showToast('❌ Failed to delete link', true);
    }
  } catch (err) {
    showToast('❌ Network error', true);
  }
}

async function showAnalytics(linkId) {
  const modal = document.getElementById('analyticsModal');
  const modalBody = document.getElementById('modalBody');
  modal.classList.add('active');

  try {
    const res = await fetch(`/links/${linkId}/analytics`);
    if (!res.ok) throw new Error('Analytics fetch failed');
    const data = await res.json();

    modalBody.innerHTML = `
      <div style="margin-bottom: 1.5rem;">
        <h4 style="color: var(--text-muted); font-size: 0.9rem;">Target Short URL</h4>
        <p style="font-size: 1.1rem; font-weight: 600; color: var(--accent-cyan);">${escapeHtml(data.short_url)}</p>
      </div>

      <div class="stats-grid" style="grid-template-columns: repeat(2, 1fr); margin-bottom: 1.5rem;">
        <div class="stat-card">
          <div class="stat-icon">👆</div>
          <div class="stat-info">
            <div class="value">${data.total_clicks}</div>
            <div class="label">Total Click Events</div>
          </div>
        </div>
        <div class="stat-card">
          <div class="stat-icon">📅</div>
          <div class="stat-info">
            <div class="value">${data.timeline.length}</div>
            <div class="label">Active Click Days</div>
          </div>
        </div>
      </div>

      <div style="margin-bottom: 1.5rem;">
        <h4 style="margin-bottom: 0.5rem;">Top Referrers</h4>
        ${data.top_referrers.length === 0 ? '<p style="color:var(--text-dim);">No referrer data yet</p>' : 
          `<ul style="list-style: none;">
            ${data.top_referrers.map(r => `<li style="display:flex; justify-content:space-between; padding:0.4rem 0; border-bottom:1px solid var(--card-border);"><span>${escapeHtml(r.name)}</span> <strong>${r.count} clicks</strong></li>`).join('')}
          </ul>`
        }
      </div>

      <div>
        <h4 style="margin-bottom: 0.5rem;">Top Browsers & User Agents</h4>
        ${data.top_browsers.length === 0 ? '<p style="color:var(--text-dim);">No browser telemetry yet</p>' : 
          `<ul style="list-style: none;">
            ${data.top_browsers.map(b => `<li style="display:flex; justify-content:space-between; padding:0.4rem 0; border-bottom:1px solid var(--card-border);"><span>${escapeHtml(b.name)}</span> <strong>${b.count} clicks</strong></li>`).join('')}
          </ul>`
        }
      </div>
    `;
  } catch (err) {
    modalBody.innerHTML = `<p style="color: var(--danger);">Failed to load analytics.</p>`;
  }
}

async function showQrModal(linkId) {
  const modal = document.getElementById('qrModal');
  const qrBody = document.getElementById('qrModalBody');
  modal.classList.add('active');

  try {
    const res = await fetch(`/links/${linkId}/qr`);
    if (!res.ok) throw new Error('QR fetch failed');
    const svgText = await res.text();
    qrBody.innerHTML = `
      <div style="margin-bottom: 1rem;">${svgText}</div>
      <p style="color: var(--text-muted); font-size: 0.85rem;">Scan with your mobile camera to test redirect.</p>
    `;
  } catch (err) {
    qrBody.innerHTML = `<p style="color: var(--danger);">Failed to load QR code.</p>`;
  }
}

function closeModal(modalId) {
  document.getElementById(modalId).classList.remove('active');
}

function filterLinks() {
  const query = document.getElementById('searchInput').value.toLowerCase();
  const filtered = allLinks.filter(l => 
    l.code.toLowerCase().includes(query) || 
    l.long_url.toLowerCase().includes(query)
  );
  renderLinks(filtered);
}

function copyToClipboard(text) {
  navigator.clipboard.writeText(text).then(() => {
    showToast('📋 Copied short link to clipboard!');
  }).catch(() => {
    showToast('❌ Clipboard copy failed', true);
  });
}

function showToast(msg, isError = false) {
  const toast = document.getElementById('toast');
  const toastMsg = document.getElementById('toastMsg');
  const toastIcon = document.getElementById('toastIcon');

  toastMsg.textContent = msg;
  toastIcon.textContent = isError ? '⚠️' : '✨';
  toast.classList.add('show');

  setTimeout(() => {
    toast.classList.remove('show');
  }, 3000);
}

function escapeHtml(str) {
  if (!str) return '';
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#039;');
}
