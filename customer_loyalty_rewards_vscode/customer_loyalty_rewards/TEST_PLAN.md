# Test plan and results

## Automated tests

Run:

```bash
python -m unittest discover -s tests -v
```

The test suite creates a temporary database for each test.

| Test | Steps | Expected result |
|---|---|---|
| Customer registration/login | Register a new email, then sign in | Customer dashboard opens |
| Valid code redemption | Sign in and submit `BOX-LOYAL-1001` | 10 points credited |
| Duplicate redemption | Submit the same code a second time | Rejected; points remain 10 |
| Unknown code | Submit an unknown code | Rejected; no points added |
| Admin access | Sign in with configured demo admin credentials | Admin dashboard opens |

## Manual acceptance checklist

- [ ] Register two different customer accounts.
- [ ] Confirm duplicate email registration is rejected.
- [ ] Sign in as a customer and check the points balance.
- [ ] Redeem a valid unused code and confirm points increase.
- [ ] Redeem the same code from the same account again; confirm rejection.
- [ ] Sign out and attempt to redeem the same code from a second account; confirm rejection.
- [ ] Submit an unknown code; confirm rejection.
- [ ] Sign in as admin and check dashboard counts.
- [ ] Generate a new code batch and copy the raw codes before leaving the page.
- [ ] Redeem one newly generated code as a customer and check admin status changes.
- [ ] Disable an unused code and confirm it cannot be redeemed.
- [ ] Try opening `/admin` without an admin session; confirm redirect to admin login.

## Results recording

Automated tests are included but must be run in the student's environment. Record the actual date, Python version, command output, and pass/fail result here after running them. Do not mark tests passed until they have been executed.
