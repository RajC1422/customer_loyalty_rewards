# Assumptions and requirement decisions

The assignment leaves several business rules open. This prototype makes the following assumptions.

1. **A code inside the box is the purchase proof.** The factory prints a unique code on an insert or tamper-evident label inside every participating product box. A customer needs physical access to the box to read it. This is a practical low-cost proof-of-possession mechanism; it does not independently prove the retail transaction or identify the retailer.
2. **One code represents one eligible box.** Every code can be redeemed once, by one customer account. Codes cannot be transferred after redemption.
3. **Each code awards a fixed number of points.** The default is 10 points. The admin can choose a point value when generating new batches.
4. **Customers identify themselves by email.** Email is unique and used as the account login. Email verification is not implemented in this classroom prototype.
5. **Customers need an account before claiming.** Points are associated with the account that first successfully redeems the code.
6. **The factory owner is the only admin role.** The prototype has one admin username/password configured through environment variables. There are no multiple staff roles or permission levels.
7. **Admin generates codes before packaging.** Newly generated raw codes are displayed once to the admin. The application stores only their SHA-256 hashes. In a real factory, a secure export/print workflow and controlled access would be needed.
8. **Unused codes can be disabled.** Admins may disable a code before it is claimed. Redeemed codes cannot be disabled or reversed through the UI.
9. **Points are a loyalty balance, not cash.** No cash conversion, reward catalogue, expiry, refunds, returns, or point spending is implemented because the brief does not define these rules.
10. **SQLite is sufficient for a local demonstration.** A single-file database keeps setup simple for a student project. A production deployment should use a managed database and backups.
11. **English UI and UTC timestamps.** The interface is English-language and timestamps are stored/displayed in UTC to avoid ambiguity.
12. **Demo credentials and codes are classroom-only.** They are included to make local evaluation straightforward. They must be replaced before any public deployment.
13. **No public deployment is supplied.** The deliverable is runnable locally. The student should deploy it and add the public URL if deployment is required.
14. **Fraud controls are proportionate to a prototype.** Unique random codes, hashed storage, one-time state transitions, database constraints, and transactional redemption reduce basic code guessing/reuse. Rate limiting, email verification, tamper-proof printing, and anomaly detection are recommended production additions.
