(function () {
  const form = document.getElementById('refundEditForm');
  if (!form) return;

  const config = window.refundEditConfig || {};
  const deductionEndpoint = config.deductionRateApi || '';
  const messages = config.messages || {};

  const fieldRefs = {
    stampAmount: document.getElementById('stamp_amount'),
    registrationFee: document.getElementById('registration_fee'),
    totalAmount: document.getElementById('total_amount'),
    deductionRate: document.getElementById('deduction_rate_id'),
    deductionAmount: document.getElementById('deduction_amount'),
    stampRefundAmount: document.getElementById('stamp_refund_amount'),
    registrationFeeRefund: document.getElementById('registration_fee_refund'),
    totalRefundAmount: document.getElementById('total_refund_amount')
  };

  const statusBox = document.getElementById('formStatus');
  const resetBtn = document.getElementById('btn_reset');
  const submitBtn = document.getElementById('btn_update');
  const officeSection = form.querySelector('[data-office-section]');

  function setStatus(text, type = 'info') {
    if (!statusBox) return;
    statusBox.textContent = text || '';
    statusBox.dataset.statusType = type;
  }

  function buildRateUrl(id) {
    if (!deductionEndpoint) return '';
    if (deductionEndpoint.endsWith('/0')) {
      return deductionEndpoint.slice(0, -1) + id;
    }
    return deductionEndpoint.replace(/0$/, id);
  }

  async function fetchDeduction(id) {
    if (!id) return null;
    const url = buildRateUrl(id);
    if (!url) return null;
    const res = await fetch(url, { headers: { 'Accept': 'application/json' } });
    if (!res.ok) throw new Error('Rate fetch failed');
    return res.json();
  }

  async function autoCalculateTotals() {
    const stamp = parseFloat(fieldRefs.stampAmount?.value) || 0;
    const reg = parseFloat(fieldRefs.registrationFee?.value) || 0;
    const total = stamp + reg;

    if (fieldRefs.totalAmount) fieldRefs.totalAmount.value = total.toFixed(2);
    if (fieldRefs.registrationFeeRefund) fieldRefs.registrationFeeRefund.value = reg.toFixed(2);

    const rateId = fieldRefs.deductionRate?.value;
    if (!rateId) return;

    try {
      const data = await fetchDeduction(rateId);
      if (!data) return;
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
      deduction = Math.round(deduction || 0);
      const stampRefund = Math.max(stamp - deduction, 0);
      const totalRefund = stampRefund + reg;

      if (fieldRefs.deductionAmount) fieldRefs.deductionAmount.value = deduction.toFixed(2);
      if (fieldRefs.stampRefundAmount) fieldRefs.stampRefundAmount.value = stampRefund.toFixed(2);
      if (fieldRefs.totalRefundAmount) fieldRefs.totalRefundAmount.value = totalRefund.toFixed(2);
    } catch (err) {
      console.error('Deduction calculation error', err);
      setStatus(messages.error || 'त्रुटी आली.', 'error');
    }
  }

  function markInvalid(wrapper, msg) {
    if (!wrapper) return;
    wrapper.classList.add('invalid');
    const error = wrapper.querySelector('.field-error');
    if (error) {
      const existing = error.dataset.original || error.textContent;
      if (!error.dataset.original) error.dataset.original = existing || '';
      error.textContent = msg;
    } else {
      const hint = document.createElement('p');
      hint.className = 'field-error';
      hint.textContent = msg;
      wrapper.appendChild(hint);
    }
  }

  function clearInvalid(wrapper) {
    if (!wrapper) return;
    wrapper.classList.remove('invalid');
    const error = wrapper.querySelector('.field-error');
    if (error && error.dataset.original !== undefined) {
      error.textContent = error.dataset.original;
    }
  }

  function validateOfficeSection() {
    if (!officeSection) return true;
    let valid = true;
    const requiredFields = officeSection.querySelectorAll('.form-field[data-required="true"] .field-control');
    requiredFields.forEach((input) => {
      const wrapper = input.closest('.form-field');
      clearInvalid(wrapper);
      if (!input.value || !input.value.trim()) {
        valid = false;
        markInvalid(wrapper, messages.officeRequired || 'कार्यालयीन माहिती आवश्यक आहे.');
      }
    });
    if (!valid) {
      setStatus(messages.officeRequired || 'कार्यालयीन माहिती आवश्यक आहे.', 'error');
    }
    return valid;
  }

  function attachDatePickers() {
    const dates = form.querySelectorAll('input[type="date"]');
    dates.forEach((input) => {
      input.addEventListener('change', () => {
        input.classList.toggle('has-value', !!input.value);
      });
      input.classList.toggle('has-value', !!input.value);
    });
  }

  function dropdownEnhancer() {
    const selects = form.querySelectorAll('select');
    selects.forEach((select) => {
      select.classList.add('enhanced-select');
      select.addEventListener('focus', () => select.classList.add('select-focus'));
      select.addEventListener('blur', () => select.classList.remove('select-focus'));
    });
  }

  function handleInputValidation(event) {
    const wrapper = event.target.closest('.form-field');
    if (wrapper && wrapper.classList.contains('invalid')) {
      if (event.target.value && event.target.value.trim()) {
        clearInvalid(wrapper);
      }
    }
  }

  form.addEventListener('input', handleInputValidation);

  [fieldRefs.stampAmount, fieldRefs.registrationFee, fieldRefs.deductionRate]
    .filter(Boolean)
    .forEach((el) => el.addEventListener('input', autoCalculateTotals));

  resetBtn?.addEventListener('click', () => {
    form.reset();
    autoCalculateTotals();
    setStatus('फॉर्म रीसेट करण्यात आला.', 'info');
  });

  form.addEventListener('submit', (event) => {
    if (!validateOfficeSection()) {
      event.preventDefault();
      return;
    }
    setStatus('प्रक्रिया चालू आहे...', 'info');
    submitBtn && (submitBtn.disabled = true);
  });

  attachDatePickers();
  dropdownEnhancer();
  autoCalculateTotals();
})();
