(function () {
  const form = document.getElementById('refundsEnterpriseForm');
  if (!form) return;

  const config = window.refundsAddConfig || {};
  const messages = config.messages || {};
  const deductionApiBase = config.deductionRateApi || '';

  const fieldIds = {
    stampAmount: form.querySelector('#stamp_amount'),
    registrationFee: form.querySelector('#registration_fee'),
    totalAmount: form.querySelector('#total_amount'),
    deductionRate: form.querySelector('#deduction_rate_id'),
    deductionAmount: form.querySelector('#deduction_amount'),
    stampRefundAmount: form.querySelector('#stamp_refund_amount'),
    registrationFeeRefund: form.querySelector('#registration_fee_refund'),
    totalRefundAmount: form.querySelector('#total_refund_amount'),
    thresholdAlert: document.getElementById('stampThresholdAlert')
  };

  const saveBtn = document.getElementById('btn_save');
  const resetBtn = document.getElementById('btn_reset');
  const statusBox = document.getElementById('formStatus');

  function setStatus(text, type = 'info') {
    if (!statusBox) return;
    statusBox.textContent = text || '';
    statusBox.dataset.statusType = type;
  }

  function fetchDeductionRate(id) {
    if (!id || deductionApiBase.includes('id=0')) {
      const url = `${deductionApiBase.replace(/0$/, '')}${id}`;
      return fetch(url).then((res) => res.json());
    }
    const separator = deductionApiBase.includes('?') ? '&' : '?';
    return fetch(`${deductionApiBase}${separator}id=${id}`).then((res) => res.json());
  }

  async function recalcAmounts() {
    const stamp = parseFloat(fieldIds.stampAmount?.value) || 0;
    const reg = parseFloat(fieldIds.registrationFee?.value) || 0;
    const total = stamp + reg;

    if (fieldIds.totalAmount) fieldIds.totalAmount.value = total.toFixed(2);
    if (fieldIds.registrationFeeRefund) fieldIds.registrationFeeRefund.value = reg.toFixed(2);

    if (fieldIds.thresholdAlert) {
      fieldIds.thresholdAlert.hidden = !(stamp > 500000);
    }

    const dedRateId = fieldIds.deductionRate?.value;
    if (!dedRateId) return;

    try {
      const data = await fetchDeductionRate(dedRateId);
      let deduction = 0;
      switch (data.rate_type) {
        case 'STAMP_PAPER':
          deduction = stamp * 0.1;
          break;
        case 'SLAB':
          if (stamp <= 20000) deduction = 200;
          else if (stamp <= 100000) deduction = stamp * 0.01;
          else deduction = 1000;
          break;
        case 'PERCENT':
          deduction = stamp * (data.rate_value / 100);
          break;
        case 'FIXED':
          deduction = data.rate_value;
          break;
        default:
          deduction = 0;
      }
      deduction = Math.round(deduction);
      const stampRefund = Math.max(stamp - deduction, 0);
      const totalRefund = stampRefund + reg;

      if (fieldIds.deductionAmount) fieldIds.deductionAmount.value = deduction.toFixed(2);
      if (fieldIds.stampRefundAmount) fieldIds.stampRefundAmount.value = stampRefund.toFixed(2);
      if (fieldIds.totalRefundAmount) fieldIds.totalRefundAmount.value = totalRefund.toFixed(2);
    } catch (err) {
      console.error('Deduction fetch error', err);
      setStatus(messages.genericError || 'त्रुटी', 'error');
    }
  }

  function validateField(fieldWrapper) {
    if (!fieldWrapper) return true;
    const control = fieldWrapper.querySelector('.field-control');
    const errorHolder = fieldWrapper.querySelector('[data-role="client-error"]');
    fieldWrapper.classList.remove('invalid');
    if (errorHolder) errorHolder.textContent = '';

    if (control?.hasAttribute('data_required') && !control.value.trim()) {
      fieldWrapper.classList.add('invalid');
      if (errorHolder) errorHolder.textContent = messages.required || 'कृपया हे फील्ड भरा.';
      return false;
    }

    if (control?.type === 'number' && control.value && isNaN(Number(control.value))) {
      fieldWrapper.classList.add('invalid');
      if (errorHolder) errorHolder.textContent = messages.numeric || 'संख्या भरा';
      return false;
    }
    return true;
  }

  function validateForm() {
    const fields = Array.from(form.querySelectorAll('.form-field'));
    return fields.map((wrapper) => validateField(wrapper)).every(Boolean);
  }

  form.addEventListener('input', (event) => {
    const wrapper = event.target.closest('.form-field');
    if (wrapper) validateField(wrapper);
  });

  [fieldIds.stampAmount, fieldIds.registrationFee, fieldIds.deductionRate]
    .filter(Boolean)
    .forEach((el) => el.addEventListener('input', recalcAmounts));

  resetBtn?.addEventListener('click', () => {
    form.reset();
    setStatus('फॉर्म क्लिअर करण्यात आला.', 'info');
    recalcAmounts();
  });

  form.addEventListener('submit', (event) => {
    if (!validateForm()) {
      event.preventDefault();
      setStatus(messages.required || 'कृपया सर्व आवश्यक फील्ड भरा.', 'error');
      return;
    }

    if (saveBtn) {
      saveBtn.disabled = true;
      saveBtn.dataset.loading = 'true';
    }
    setStatus('प्रक्रिया सुरू आहे...', 'info');
  });

  recalcAmounts();
})();
