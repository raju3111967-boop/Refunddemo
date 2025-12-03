(function () {
  const searchInput = document.getElementById('refundSearch');
  const tableBody = document.getElementById('refundTableBody');
  const statusFilters = document.querySelectorAll('.status-pill');
  const config = window.refundsListConfig || {};

  if (!tableBody) return;

  function applyFilters() {
    const query = (searchInput?.value || '').toLowerCase();
    const activeStatus = document.querySelector('.status-pill.active')?.dataset.filter || '';

    let visibleRows = 0;

    tableBody.querySelectorAll('tr').forEach((row) => {
      const text = row.textContent.toLowerCase();
      const status = row.dataset.status;
      const matchesText = text.includes(query);
      const matchesStatus = !activeStatus || status === activeStatus;
      const shouldShow = matchesText && matchesStatus;
      row.style.display = shouldShow ? '' : 'none';
      if (shouldShow) visibleRows += 1;
    });

    if (visibleRows === 0 && query) {
      const emptyRow = document.createElement('tr');
      emptyRow.innerHTML = `<td colspan="8" class="empty-state">${config.messages?.noResults || 'जुळणारी नोंद नाही'}</td>`;
      tableBody.appendChild(emptyRow);
    } else {
      const leftover = tableBody.querySelectorAll('tr .empty-state');
      leftover.forEach((cell) => cell.parentElement.remove());
    }
  }

  searchInput?.addEventListener('input', () => {
    const emptyRows = [...tableBody.querySelectorAll('tr')].filter((tr) => tr.querySelector('.empty-state'));
    emptyRows.forEach((row) => row.remove());
    applyFilters();
  });

  statusFilters.forEach((pill) => {
    pill.addEventListener('click', () => {
      if (pill.classList.contains('active')) {
        pill.classList.remove('active');
      } else {
        statusFilters.forEach((p) => p.classList.remove('active'));
        pill.classList.add('active');
      }
      applyFilters();
    });
  });
})();
