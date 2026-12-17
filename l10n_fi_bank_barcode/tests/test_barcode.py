from odoo.addons.account.tests.common import AccountTestInvoicingCommon
from odoo.tests import tagged


@tagged('post_install', '-at_install')
class TestBankBarcode(AccountTestInvoicingCommon):

    inputs = [
        ({
            # v5
            'iban': 'FI2350000110000238',
            'amount': 30.00,
            'payment_reference': 'RF123891798',
            'date': '2016-06-09',
        }, '523500001100002380000300012000000000000003891798160609'),
        ({
            # v4
            'iban': 'FI9657202320053451',
            'amount': 384.70,
            'payment_reference': '902296556534',
            'date': '2016-06-01',
        }, '496572023200534510003847000000000000902296556534160601'),
        ({
            # Invalid iban. No FI
            'iban': '9657202320053451',
            'amount': 384.70,
            'payment_reference': '902296556534',
            'date': '2016-06-01',
        }, False),
        ({
            # Invalid iban. Too short
            'iban': 'FI965720232005345',
            'amount': 384.70,
            'payment_reference': '902296556534',
            'date': '2016-06-01',
        }, False),
        ({
            # Invalid iban. Only FI* allowed
            'iban': 'DE9657202320053451',
            'amount': 384.70,
            'payment_reference': '902296556534',
            'date': '2016-06-01',
        }, False),
        ({
            # payment_reference just long enough
            'iban': 'FI9657202320053452',
            'amount': 384.70,
            'payment_reference': '20981958478930298394',
            'date': '2016-06-01',
        },'496572023200534520003847000020981958478930298394160601'),
        ({
            # payment_reference just short enough
            'iban': 'FI9657202320053453',
            'amount': 384.70,
            'payment_reference': '6534',
            'date': '2016-06-01',
        },'496572023200534530003847000000000000000000006534160601'),
        ({
            # payment_reference too short
            'iban': 'FI9657202320053454',
            'amount': 384.70,
            'payment_reference': '90',
            'date': '2016-06-01',
        }, False),
        ({
            # payment_reference too long
            'iban': 'FI9657202320053455',
            'amount': 384.70,
            'payment_reference': '1092878509387829382910293',
            'date': '2016-06-01',
        }, False),
        ({
            # RF payment_reference just short enough
            'iban': 'FI2350000110000237',
            'amount': 30.00,
            'payment_reference': 'RF12389179829012211567802',
            'date': '2016-06-09',
        }, '523500001100002370000300012389179829012211567802160609'),
        ({
            # RF payment_reference just long enough
            'iban': 'FI2350000110000236',
            'amount': 30.00,
            'payment_reference': 'RF121798',
            'date': '2016-06-09',
        }, '523500001100002360000300012000000000000000001798160609'),
        ({
            # RF payment_reference too long
            'iban': 'FI2350000110000235',
            'amount': 30.00,
            'payment_reference': 'RF123891798290122115678202',
            'date': '2016-06-09',
        }, False),
        ({
            # RF payment_reference too short
            'iban': 'FI2350000110000234',
            'amount': 30.00,
            'payment_reference': 'RF12334',
            'date': '2016-06-09',
        }, False),
        ({
            # Rounding of amount
            'iban': 'FI2034499400115782',
            'amount': 2176.20,
            'payment_reference': '10084579',
            'date': '2018-02-23',
        }, '420344994001157820021762000000000000000010084579180223'),
        ({
            # Maximum amount supported by barcode (999999.99)
            'iban': 'FI2034499400115783',
            'amount': 999999.99,
            'payment_reference': '10084579',
            'date': '2018-02-23',
        }, '420344994001157839999999900000000000000010084579180223'),
        ({
            # Amount at 1 million euros resets amount section to zero
            'iban': 'FI2034499400115784',
            'amount': 1000000.00,
            'payment_reference': '10084579',
            'date': '2018-02-23',
        }, '420344994001157840000000000000000000000010084579180223'),
        ({
            # Amount over 1 million euros (v5) resets amount section to zero
            'iban': 'FI2350000110000239',
            'amount': 1234567.89,
            'payment_reference': 'RF123891798',
            'date': '2016-06-09',
        }, '523500001100002390000000012000000000000003891798160609'),
    ]

    def setUp(self):
        super(TestBankBarcode, self).setUp()
        self.env = self.env(context=dict(self.env.context, tracking_disable=True))

        self.partner = self.env['res.partner'].create({
            'name': 'testpartner',
        })

    def _create_barcode_invoice(self, invoice_fields):
        acc = self.env['res.partner.bank'].create({
            'account_number': invoice_fields['iban'],
            'bank_bic': 'TESTBANKBIC',
            'partner_id': self.partner.id,
        })

        inv = self.init_invoice(
            'in_invoice',
            self.partner,
            invoice_date=invoice_fields['date'],
            amounts=[invoice_fields['amount']],
        )
        inv.currency_id = self.env.ref('base.EUR') # bypass "can't write on invisible field" error
        inv.partner_bank_id = acc
        inv.invoice_date_due = invoice_fields['date']
        inv.payment_reference = invoice_fields['payment_reference']
        return inv

    def test_barcode(self):
        assert self.partner
        barcode_len = 54
        for test_input, expected in self.inputs:
            result = self._create_barcode_invoice(test_input).bank_barcode
            self.assertEqual(
                result,
                expected,
                "The barcode is the 54-character Finnish bank barcode for "
                f"this IBAN, amount, reference, and due date ({test_input!r}).",
            )
            if result:
                self.assertEqual(len(result), barcode_len, 'Invalid bank barcode length')
