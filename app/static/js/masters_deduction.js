document.addEventListener('DOMContentLoaded', () => {
  const selectAll = document.getElementById('selectAllRates');
  const checkboxes = Array.from(document.querySelectorAll('.rate-checkbox'));
  const bulkBtn = document.getElementById('bulkDeleteBtn');
  const selectionCount = document.getElementById('bulkSelectionCount');
  const bulkIdsInput = document.getElementById('bulkRateIds');
  const bulkForm = document.getElementById('bulkDeleteForm');
  const deleteButtons = Array.from(document.querySelectorAll('.delete-link[data-rate-id]'));
  const modal = document.getElementById('deleteModal');
  const modalMessage = document.getElementById('modalMessage');
  const modalConfirmBtn = document.getElementById('modalConfirmBtn');
  const modalCancelBtns = Array.from(document.querySelectorAll('[data-dismiss="modal"]'));
  const singleDeleteForm = document.getElementById('singleDeleteForm');

  let pendingDeleteId = null;

  function updateBulkState() {
    const selected = checkboxes.filter(cb => cb.checked).map(cb => cb.value);
    bulkIdsInput.value = selected.join(',');
    const count = selected.length;
    bulkBtn.disabled = count === 0;
    selectionCount.textContent = count === 0
      ? 'कृपया नोंदी निवडा.'
      : `${count} नोंदी निवडल्या आहेत.`;
    if (selectAll) {
      selectAll.checked = count > 0 && count === checkboxes.length;
      selectAll.indeterminate = count > 0 && count < checkboxes.length;
    }
  }

  selectAll?.addEventListener('change', () => {
    checkboxes.forEach(cb => {
      cb.checked = selectAll.checked;
    });
    updateBulkState();
  });

  checkboxes.forEach(cb => cb.addEventListener('change', updateBulkState));

  bulkForm?.addEventListener('submit', event => {
    if (bulkBtn.disabled) {
      event.preventDefault();
    } else if (!confirm('निवडलेल्या नोंदी हटवायच्या का?')) {
      event.preventDefault();
    }
  });

  function openModal(rateId, rateName) {
    pendingDeleteId = rateId;
    modalMessage.textContent = `${rateName} कपात दर हटवण्याची पुष्टी करा.`;
    modal.classList.add('active');
    modal.setAttribute('aria-hidden', 'false');
  }

  function closeModal() {
    pendingDeleteId = null;
    modal.classList.remove('active');
    modal.setAttribute('aria-hidden', 'true');
  }

  deleteButtons.forEach(btn => {
    btn.addEventListener('click', () => {
      const rateId = btn.getAttribute('data-rate-id');
      const rateName = btn.getAttribute('data-rate-name');
      openModal(rateId, rateName);
    });
  });

  modalConfirmBtn?.addEventListener('click', () => {
    if (!pendingDeleteId) return;
    singleDeleteForm.action = `/masters/deduction-rates/delete/${pendingDeleteId}`;
    singleDeleteForm.submit();
    closeModal();
  });

  modalCancelBtns.forEach(btn => btn.addEventListener('click', closeModal));

  modal?.addEventListener('click', event => {
    if (event.target === modal) {
      closeModal();
    }
  });

  updateBulkState();
});
