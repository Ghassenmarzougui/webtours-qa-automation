# Test report

Executed: 20 | Passed: 11 | Failed: 9

## Failures

### ITI_PT: Cannot read another user's itinerary
- Data: edited cookie
- Expected: Other user's flight is hidden
- Observed: AssertionError: another user's itinerary is readable
- Screenshot: evidence/test_ITI_PT_0.png

### LOG_PT: Password not exposed in URL
- Data: jojo / wrongpass1
- Expected: No URL contains the password
- Observed: AssertionError: password sent in a URL
- Screenshot: evidence/test_LOG_PT_0.png

### PAY_ET: Letters in card number
- Data: abcd
- Expected: Payment is refused
- Observed: AssertionError: letters accepted as card number
- Screenshot: evidence/test_PAY_ET_0.png

### PAY_BT: 1-digit card number
- Data: 1
- Expected: Payment is refused
- Observed: AssertionError: 1-digit card accepted
- Screenshot: evidence/test_PAY_BT_0.png

### PAY_PT: Card number not stored in cookie
- Data: save card ticked
- Expected: Cookie does not contain the card number
- Observed: AssertionError: card number stored in clear text in a cookie
- Screenshot: evidence/test_PAY_PT_0.png

### REG_BT: 1-character password
- Data: password a
- Expected: Signup is refused
- Observed: AssertionError: 1-character password accepted
- Screenshot: evidence/test_REG_BT_0.png

### SEA_ET: Same departure and arrival
- Data: Denver to Denver
- Expected: Search is refused
- Observed: AssertionError: flights offered from Denver to Denver
- Screenshot: evidence/test_SEA_ET_0.png

### SEA_BT: Zero passengers
- Data: 0
- Expected: Search is refused
- Observed: AssertionError: 0 passengers accepted
- Screenshot: evidence/test_SEA_BT_0.png

### SEA_PT: Search without login
- Data: direct URL
- Expected: Search form is not available
- Observed: AssertionError: search form open without login
- Screenshot: evidence/test_SEA_PT_0.png
