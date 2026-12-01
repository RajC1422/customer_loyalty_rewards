# AI usage log

This log documents the AI-assisted design/build process for this submission. The student should review it, add their actual tool names and dates, and be ready to explain each decision. The interactions below describe the prompts and the verification/fixes applied during implementation.

## Key prompts / interactions

1. **Requirements breakdown** — Prompt: “Read the Customer Loyalty Rewards System assignment and list the functional requirements, repository files, and demo flow.”  
   Outcome: identified purchase proof, fraud/code reuse prevention, owner monitoring, documentation, tests, and commit history.

2. **Architecture selection** — Prompt: “Suggest a beginner-friendly Python architecture for a box-code loyalty system that can run in VS Code.”  
   Outcome: selected Flask + SQLite to avoid a complex deployment/database setup.

3. **Purchase verification design** — Prompt: “How can a customer prove they bought a boxed product without integrating with a retailer?”  
   Outcome: chose a unique code placed inside each box. Documented the limitation that this proves possession of a valid package code, not the retail payment itself.

4. **Fraud prevention review** — Prompt: “Review the reward-code flow for guessing, reuse, and simultaneous redemption risks.”  
   Outcome: added random high-entropy codes, hash-only storage, transaction, conditional update, and a unique redemption constraint.

5. **Customer interface** — Prompt: “Create registration, login, points dashboard, and redemption history pages.”  
   Outcome: Flask templates with server-side validation and password hashing.

6. **Admin interface** — Prompt: “Create an owner dashboard to monitor customers, points, code status, and recent activity.”  
   Outcome: dashboard statistics, leaderboard, audit events, code generation, and disabling of unused codes.

7. **AI mistake found and corrected #1: readable-code storage** — An initial design idea stored the raw reward code in the database for lookup. During security review, this was identified as exposing every unredeemed code to anyone who obtained a database copy.  
   **Fix:** store only SHA-256 hashes and show generated raw codes to the admin once at creation time. The README explains that the factory must securely print/store the codes.

8. **AI mistake found and corrected #2: check-then-update race condition** — A naive redemption implementation could check that a code was unused, then separately update it. Two near-simultaneous requests could both pass the check.  
   **Fix:** use `BEGIN IMMEDIATE`, a conditional `UPDATE ... WHERE status='unused'`, check the affected row count, and enforce a unique constraint on `redemptions.reward_code_id`.

9. **Test review** — Prompt: “Write automated tests for registration, valid redemption, duplicate redemption, invalid code, and admin login.”  
   Outcome: added `unittest` tests using a temporary database.

## How the student should demonstrate AI evaluation

- Explain why a code inside the box is a reasonable proof-of-possession approach and its limitations.
- Point to the code-hash function and explain why raw codes are not stored.
- Explain the transaction and unique constraint that stop duplicate claims.
- Run the test suite and show the duplicate-redemption test.
- Change the assumptions or points policy and explain how the implementation would change.

**Important:** This is a prepared development log. Update it to match the actual AI tools, prompts, and review steps you personally used. Do not claim to have run interactions you did not perform.
