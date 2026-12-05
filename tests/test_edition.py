import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'scripts'))
from package_edition import verify
from statement_checks import check_statements
from recover_sources import recover


class EditionChecks(unittest.TestCase):
    def setUp(self):
        td = tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.folder = Path(td.name)
        self.data = self.folder/'data'
        shutil.copytree(ROOT/'data', self.data)

    def test_source_statements_reproduce(self):
        result = check_statements(self.data)
        self.assertEqual(result['cash_bridge'], dict(opening=72278, operating=-13452, investing=-1884,
            financing=-1834, net_change=-17170, closing=55108, supplemental_interest_paid=99,
            financing_component_sum=-1834, printed_financing_minus_components=0))
        self.assertEqual(sum(result['contributions_change_by_category'].values()), -512652)
        self.assertEqual(result['allocation_change'], -550)

    def test_source_dollar_change_rejected(self):
        p = self.data/'revenue.csv'
        p.write_text(p.read_text().replace('131834','131835'))
        with self.assertRaisesRegex(ValueError, 'FY2025 revenue.csv.*469886'):
            check_statements(self.data)

    def test_balancing_category_errors_rejected(self):
        p = self.data/'revenue.csv'
        p.write_text(p.read_text().replace('131834','131835').replace('14489','14488'))
        with self.assertRaisesRegex(ValueError,'change in Local/state/federal'):
            check_statements(self.data)

    def test_offsetting_source_amounts_rejected_even_when_closing_cash_matches(self):
        financing = self.data / 'cash_financing.csv'
        investing = self.data / 'cash_investing.csv'
        financing.write_text(financing.read_text().replace('-1834', '-2834'))
        investing.write_text(investing.read_text().replace('-4134', '-3134'))
        self.assertEqual(-13452 + (2250-3134) - 2834, -17170)
        with self.assertRaisesRegex(ValueError, 'FY2025 financing line Copier lease payments'):
            check_statements(self.data)

    def test_wrong_original_financing_classification_rejected(self):
        financing = self.data / 'cash_financing.csv'
        financing.write_text('FY2025_financing_line,amount_usd,FY2024_amount_usd\n'
                             'Copier lease payments,-2834,-1783\nInterest paid on lease,-884,-31021\n')
        with self.assertRaisesRegex(ValueError, 'financing categories'):
            check_statements(self.data)

    def test_supplemental_interest_is_checked_outside_rollforward(self):
        path = self.data / 'cash_statement.csv'
        path.write_text(path.read_text().replace('99,787', '884,787'))
        with self.assertRaisesRegex(ValueError, 'FY2025 statement line Supplemental interest paid'):
            check_statements(self.data)

    def test_comparative_year_preserves_discrepancy_as_printed(self):
        result = check_statements(self.data)['comparative_FY2024_cash_bridge']
        self.assertEqual((result['financing'], result['financing_component_sum'],
                          result['printed_financing_minus_components']), (-32809, -32804, -5))
        self.assertEqual((result['net_change'], result['closing']), (-136499, 72278))

    def test_duplicate_row_rejected(self):
        p = self.data/'cash.csv'
        p.write_text(p.read_text() + p.read_text().splitlines()[2]+'\n')
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            check_statements(self.data)

    def test_missing_financing_row_rejected(self):
        p = self.data/'cash_financing.csv'
        p.write_text('\n'.join(p.read_text().splitlines()[:-1])+'\n')
        with self.assertRaisesRegex(ValueError, 'financing categories'):
            check_statements(self.data)

    def test_row_order_irrelevant_to_financial_result(self):
        p = self.data/'expense.csv'
        rows = p.read_text().splitlines()
        p.write_text('\n'.join([rows[0], *reversed(rows[1:])])+'\n')
        self.assertEqual(check_statements(self.data), check_statements(ROOT/'data'))

    def test_changed_existing_retrieval_retained(self):
        p = self.folder/'sample'
        p.write_bytes(b'existing')
        with self.assertRaisesRegex(ValueError, 'digest'):
            recover(dict(file='sample',sha256='0'*64), self.folder)
        self.assertEqual(p.read_bytes(), b'existing')

    def test_release_inventory_and_missing_exhibit(self):
        dest = self.folder/'edition'
        shutil.copytree(ROOT, dest, ignore=shutil.ignore_patterns('.git','dist','__pycache__'))
        files = verify(dest)
        self.assertIn('docs/CASH_FLOW_CORRECTION_2026-12-04.md', files)
        self.assertIn('sources/extracts/Cash_Flow_June_packet_p49.pdf', files)
        pdf = dest/'sources/originals/City_September21_2026_Statement.pdf'
        pdf.write_bytes(b'')
        with self.assertRaisesRegex(ValueError, 'empty or changed'):
            verify(dest)

    def test_unreviewed_new_exhibit_surfaced(self):
        dest = self.folder/'edition'
        shutil.copytree(ROOT, dest, ignore=shutil.ignore_patterns('.git','dist','__pycache__'))
        (dest/'docs/new-example.md').write_text('New release example')
        with self.assertRaisesRegex(ValueError, 'Inventory differs'):
            verify(dest)


if __name__ == '__main__':
    unittest.main()
