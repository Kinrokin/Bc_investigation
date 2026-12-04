"""Read the distributed data and reconcile signed US dollars to the independent statements."""
import csv
from datetime import date
from decimal import Decimal
from pathlib import Path


def index_rows(data, name, key):
    with (data / (name + '.csv')).open(encoding='utf-8-sig', newline='') as stream:
        rows = {}
        for row in csv.DictReader(stream):
            value = row[key]
            if not value or value in rows or None in row or None in row.values():
                raise ValueError(f'{name}.csv: missing or duplicate row/field near {value!r}')
            rows[value] = row
    if not rows:
        raise ValueError(f'{name}.csv: no rows')
    return rows


def total(table, column):
    return sum(Decimal(item[column]) for item in table.values())


def check_statements(data):
    # Independent anchors are the published pages; checks never replace the exhibits.
    data = Path(data)
    rev = index_rows(data, 'revenue', 'category')
    exp = index_rows(data, 'expense', 'category')
    hist = index_rows(data, 'history', 'fiscal_year_end_June')
    bal = index_rows(data, 'balance', 'metric')
    op = index_rows(data, 'cash', 'FY2025cashflowline')
    financing = index_rows(data, 'cash_financing', 'FY2025_financing_line')
    awards = index_rows(data, 'uw', 'agency')
    internal = index_rows(data, 'internal', 'line')
    cdbg = index_rows(data, 'cdbg', 'id')
    provisional = index_rows(data, 'provisional_MAP', 'FY')
    validated = []

    def compare(label, got, expected):
        if got != expected:
            raise ValueError(f'{label}: observed {got}, expected {expected}')
        validated.append(label)

    group = ('Local/state/federal grants', 'Contributions', 'PPP loan and interest forgiveness',
             'United Way', 'CDBG', 'Contributed nonfinancial assets')
    years = [('2024', 933797, 842679, 720301), ('2025', 469885, 733865, 207649)]
    for year, income, spending, grants in years:
        col = 'FY' + year
        prefix = f'June packet p47 {col} '
        compare(prefix + 'revenue.csv total', total(rev, col), income)
        compare(prefix + 'expense.csv total', total(exp, col), spending)
        compare(prefix + 'contributions subtotal', sum(Decimal(rev[k][col]) for k in group), grants)
        compare(prefix + 'history.csv revenue', Decimal(hist[year]['revenue']), income)
        compare(prefix + 'history.csv expenses', Decimal(hist[year]['expenses']), spending)
        for name, key in [('Total assets','assets'), ('Total liabilities','liabilities'), ('Total net assets','net_assets')]:
            compare(f'June packet p46 {col} {name}', Decimal(bal[name][col]), Decimal(hist[year][key]))
    for year,row in hist.items():
        compare(f'history.csv {year} accounting identity', Decimal(row['assets'])-Decimal(row['liabilities']), Decimal(row['net_assets']))
    changes = {k: int(rev[k]['FY2025'])-int(rev[k]['FY2024']) for k in group}
    expected_changes = (-321135, -128255, -68348, 2836, 0, 2250)
    for (category, change), expected in zip(changes.items(), expected_changes):
        compare('June packet p47 change in ' + category, change, expected)
    compare('June packet p47 six-row change', sum(changes.values()), -512652)
    compare('June packet pp46–49 net asset movement', Decimal(bal['Total net assets']['FY2025'])-Decimal(bal['Total net assets']['FY2024']), Decimal(op['Change in net assets']['amount']))
    operating, financing_total = total(op, 'amount'), total(financing, 'amount_usd')
    compare('June packet p49 operating cash flow', operating, -13452)
    compare('cash_financing.csv financing categories', set(financing), {'Copier lease payments', 'Interest paid on lease'})
    compare('June packet p49 copier lease payments', Decimal(financing['Copier lease payments']['amount_usd']), -2834)
    compare('June packet p49 interest on lease', Decimal(financing['Interest paid on lease']['amount_usd']), -884)
    compare('June packet p49 financing cash flow', financing_total, -3718)
    opening = Decimal(bal['Cash']['FY2024'])
    closing = Decimal(bal['Cash']['FY2025'])
    compare('June packet p49 opening cash', opening, 72278)
    compare('June packet p49 closing cash', closing, 55108)
    compare('June packet p49 cash movement', closing-opening, -17170)
    compare('June packet p49 cash roll-forward', opening+operating+financing_total, closing)
    award = awards['Bartlett Center']
    compare('United Way 2025 report PDF p11 allocation', Decimal(award['2025allocation']), 34390)
    compare('United Way 2025 report PDF p11 approved allocation', Decimal(award['2026approved']), 33840)
    compare('June packet p32 internal actual revenue', total(internal, 'actual8months'), Decimal('380842.56'))
    for key, elapsed in [('G04', 14), ('G05', 52)]:
        row = cdbg[key]
        compare(f'June packet p6 {key} receipt to payment',
                (date.fromisoformat(row['recorded_paid']) - date.fromisoformat(row['reference_date'])).days, elapsed)
    for year,row in provisional.items():
        start, end = map(date.fromisoformat, (row['start'],row['end']))
        compare(f'provisional MAP FY{year} fiscal period only', (start<=end, start.month, end<=date(int(year),6,30)), (True,7,True))
        if not Decimal(row['PROVISIONAL_amount']).is_finite():
            raise ValueError(f'provisional amount in FY{year} is non-finite')
    return {'checks':validated, 'units':'US dollars unless the check is labeled days or period',
            'contributions_change_by_category':changes,
            'cash_bridge':{'opening':int(opening),'operating':int(operating),'financing':int(financing_total),'closing':int(closing)},
            'allocation_change':int(award['2026approved'])-int(award['2025allocation']),
            'assessment_award_paid_to_date_usd':7200,
            'limits':'The assessment award has no payment date on the cited page. MAP amounts are provisional. Fiscal recognition and calendar allocations have distinct bases.'}
