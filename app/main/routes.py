from collections import defaultdict
from datetime import datetime
from decimal import Decimal, InvalidOperation

from flask import render_template
from flask_login import login_required
from sqlalchemy.orm import joinedload

from app.models import RefundCase
from . import main_bp


MONTH_LABELS_MR = [
    'जाने', 'फेब', 'मार्च', 'एप्रि', 'मे', 'जून',
    'जुलै', 'ऑग', 'सप्ट', 'ऑक्ट', 'नोव्ह', 'डिस'
]

STATUS_LABELS = {
    'completed': 'पूर्ण',
    'in-review': 'परीक्षणात',
    'pending': 'प्रलंबित'
}


def _to_decimal(value):
    try:
        return Decimal(value)
    except (TypeError, InvalidOperation):
        return Decimal('0')


def _format_currency(value):
    amount = _to_decimal(value)
    return f"₹ {amount:,.2f}"


def _derive_case_status(case: RefundCase) -> str:
    if case.stamp_order_date or case.registration_fee_order_date:
        return 'completed'
    if case.scrutiny_date or case.deface_date or case.stamp_remark_submission_date:
        return 'in-review'
    return 'pending'


def _status_label(slug: str) -> str:
    return STATUS_LABELS.get(slug, STATUS_LABELS['pending'])


def _marathi_month_label(month_index: int) -> str:
    return MONTH_LABELS_MR[(month_index - 1) % 12]


def _format_date_marathi(dt: datetime | None) -> str:
    if not dt:
        return '—'
    return f"{dt.day:02d} {_marathi_month_label(dt.month)} {dt.year}"


def _month_sequence(reference: datetime, months: int = 12):
    year = reference.year
    month = reference.month
    seq = []
    for _ in range(months):
        seq.append((year, month))
        month -= 1
        if month == 0:
            month = 12
            year -= 1
    return list(reversed(seq))


def _build_dashboard_payload():
    cases = (
        RefundCase.query
        .options(joinedload(RefundCase.stamp_type))
        .order_by(RefundCase.created_at.desc())
        .all()
    )

    total_cases = len(cases)
    completed_cases = sum(1 for case in cases if case.stamp_order_date or case.registration_fee_order_date)
    pending_cases = total_cases - completed_cases

    month_totals = defaultdict(lambda: Decimal('0'))
    stamp_totals = defaultdict(lambda: Decimal('0'))
    year_totals = defaultdict(int)

    for case in cases:
        if case.created_at:
            key = case.created_at.strftime('%Y-%m')
            month_totals[key] += _to_decimal(case.total_refund_amount)
            year_totals[case.created_at.year] += 1

        stamp_label = case.stamp_type.stamp_type if case.stamp_type else 'अनिर्दिष्ट'
        stamp_totals[stamp_label] += _to_decimal(case.total_refund_amount)

    today = datetime.utcnow()
    month_key = today.strftime('%Y-%m')
    month_sequence = _month_sequence(today)

    monthly_refunds = [
        {
            'label': _marathi_month_label(month),
            'value': float(month_totals.get(f"{year:04d}-{month:02d}", Decimal('0')))
        }
        for year, month in month_sequence
    ]

    stamp_type_breakdown = [
        {'label': label, 'value': float(amount)}
        for label, amount in stamp_totals.items()
    ] or [{'label': 'Unspecified', 'value': 0}]

    yearly_trend = [
        {'label': str(year), 'value': count}
        for year, count in sorted(year_totals.items())
    ]

    monthly_summary_amount = month_totals.get(month_key, Decimal('0'))

    recent_entries = []
    for case in cases[:6]:
        status_slug = _derive_case_status(case)
        recent_entries.append({
            'case_no': case.case_number or f"RFC-{case.id:04d}",
            'applicant': case.party_name,
            'stamp_amount': _format_currency(case.stamp_amount),
            'refund_amount': _format_currency(case.total_refund_amount),
            'date': _format_date_marathi(case.created_at),
            'status_slug': status_slug,
            'status_label': _status_label(status_slug)
        })

    dashboard_metrics = {
        'total_cases': total_cases,
        'pending_approvals': pending_cases,
        'completed_refunds': completed_cases,
        'monthly_summary': _format_currency(monthly_summary_amount)
    }

    return {
        'dashboard_metrics': dashboard_metrics,
        'monthly_refunds': monthly_refunds,
        'stamp_type_breakdown': stamp_type_breakdown,
        'stamp_type_pie': stamp_type_breakdown,
        'yearly_trend': yearly_trend,
        'recent_refunds': recent_entries
    }


@main_bp.route('/')
@main_bp.route('/dashboard')
@login_required
def index():
    payload = _build_dashboard_payload()
    return render_template('dashboard.html', title='मुद्रांक परतावा डॅशबोर्ड', **payload)
