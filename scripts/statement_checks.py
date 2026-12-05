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
    investing = index_rows(data, 'cash_investing', 'line')
    cash_statement = index_rows(data, 'cash_statement', 'line')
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
    # Independently transcribed from the issuer's statement (packet p49, audit p7).
    # Check line identity and values before adding. Offset errors can preserve totals.
    operating_lines = {
        'Change in net assets': -263980, 'Depreciation/amortization': 7753,
        'Noncash contribution adjustment': -2250, 'Decrease in accounts receivable': 76268,
        'Decrease in grants receivable': 162156, 'Decrease in pledge receivable': 5732,
        'Increase in prepaid expenses': -3766, 'Building ROU asset': -97021,
        'Increase in accounts payable': 1700, 'Increase in accrued payroll': 1136,
        'Increase in audit fees': 50, 'Building lease liability': 98770,
    }
    compare('June packet p49 FY2025 operating lines', set(op), set(operating_lines))
    for label, expected in operating_lines.items():
        compare('June packet p49 FY2025 operating line ' + label, Decimal(op[label]['amount']), expected)
    sections = [
        ('financing', financing, ('amount_usd', 'FY2024_amount_usd'),
         {'Copier lease payments': (-1834, -1783), 'Building lease payments': (0, -31021)}),
        ('investing', investing, ('FY2025', 'FY2024'),
         {'Noncash contribution': (2250, 0), 'Proceeds from sale of property and equipment': (0, 7931),
          'Purchases of property and equipment': (-4134, -24936)}),
        ('statement', cash_statement, ('FY2025', 'FY2024'),
         {'Opening cash': (72278, 208777), 'Net operating': (-13452, -86685),
          'Net investing': (-1884, -17005), 'Net financing': (-1834, -32809),
          'Net change': (-17170, -136499), 'Closing cash': (55108, 72278),
          'Supplemental interest paid': (99, 787)}),
    ]
    for name, table, columns, source_lines in sections:
        compare(f'June packet p49 {name} categories', set(table), set(source_lines))
        for label, expected in source_lines.items():
            for year, column, value in zip(('FY2025', 'FY2024'), columns, expected):
                compare(f'June packet p49 {year} {name} line {label}', Decimal(table[label][column]), value)
    bridges = {}
    for year, financing_column, expected_difference in [('FY2025', 'amount_usd', 0), ('FY2024', 'FY2024_amount_usd', -5)]:
        values = {line: int(row[year]) for line, row in cash_statement.items()}
        prefix = 'June packet p49 ' + year + ' '
        if year == 'FY2025':
            compare(prefix + 'operating subtotal', total(op, 'amount'), values['Net operating'])
            compare(prefix + 'opening balance sheet cash', Decimal(bal['Cash']['FY2024']), values['Opening cash'])
        compare(prefix + 'investing subtotal', total(investing, year), values['Net investing'])
        financing_detail = int(total(financing, financing_column))
        difference = values['Net financing'] - financing_detail
        compare(prefix + 'printed financing subtotal minus component sum', difference, expected_difference)
        compare(prefix + 'three activity subtotals', sum(values[k] for k in ('Net operating', 'Net investing', 'Net financing')), values['Net change'])
        compare(prefix + 'cash roll-forward', values['Opening cash'] + values['Net change'], values['Closing cash'])
        compare(prefix + 'closing balance sheet cash', Decimal(bal['Cash'][year]), values['Closing cash'])
        bridges[year] = dict(opening=values['Opening cash'], operating=values['Net operating'], investing=values['Net investing'],
                             financing=values['Net financing'], net_change=values['Net change'], closing=values['Closing cash'],
                             supplemental_interest_paid=values['Supplemental interest paid'], financing_component_sum=financing_detail,
                             printed_financing_minus_components=difference)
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
            'cash_bridge':bridges['FY2025'], 'comparative_FY2024_cash_bridge':bridges['FY2024'],
            'allocation_change':int(award['2026approved'])-int(award['2025allocation']),
            'assessment_award_paid_to_date_usd':7200,
            'limits':'The assessment award has no payment date on the cited page. MAP amounts are provisional. Fiscal recognition and calendar allocations have distinct bases.'}
