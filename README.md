# Visitor Memories — Photo Slideshow

A Flask web app where visitors submit photos with consent. New photos appear in a shared browser slideshow, and returning visitors are recognised by their email address so their earlier photos remain in the display.

## Features

- Visitor name and email form.
- Multi-photo upload (JPG/JPEG/PNG).
- Required public-display consent.
- 8 MB per-image and 10-image per-submission limits.
- Image-byte validation with Pillow.
- Returning-visitor matching by normalized email.
- Browser slideshow that refreshes every four seconds.
- Admin dashboard to view visitors and delete photos.

## Technology

Python 3.10+, Flask, SQLite, Pillow, HTML, CSS and JavaScript.

## Setup

1. Install Python 3.10 or newer.
2. Open this folder in VS Code.
3. Create and activate a virtual environment:

   **Windows PowerShell**
   ```powershell
   py -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

   **macOS/Linux**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

4. Install packages:
   ```bash
   pip install -r requirements.txt
   ```
5. Copy `.env.example` to `.env`, then set a long random `SECRET_KEY` and an `ADMIN_PASSWORD_HASH`. The app reads environment variables; to load `.env` automatically, install `python-dotenv` and add `load_dotenv()` near the top of `app.py`, or set the variables in your terminal.
6. Generate an admin password hash:
   ```bash
   python -c "from werkzeug.security import generate_password_hash; print(generate_password_hash('choose-a-password'))"
   ```
   Set the printed value as `ADMIN_PASSWORD_HASH`. Do not put the plain password in GitHub.
7. Run:
   ```bash
   python app.py
   ```
8. Open `http://127.0.0.1:5000`.

## Pages

- `/` — home page
- `/upload` — visitor upload form
- `/slideshow` — open this page on the TV/computer browser
- `/admin/login` — admin login
- `/admin` — visitor and photo management after login

## Tests

Run:
```bash
python -m unittest discover -s tests -v
```

Record the actual test results in your submission. The tests use a temporary database and upload folder.

## GitHub submission

Create one **public** repository. Do not upload `.env`, `venv/`, `database.db`, or private visitor photos. Commit meaningful stages rather than only one final commit. Example commit sequence:

1. `Initial Flask project structure`
2. `Add visitor and photo database models`
3. `Build visitor upload form and validation`
4. `Implement shared slideshow API and display`
5. `Add admin dashboard and photo deletion`
6. `Add documentation and tests`

Push the repository and put its public URL here: **Deployed link:** not deployed yet.

## Important prototype limitations

This is an educational single-server prototype, not a production public photo service. Before public deployment add HTTPS, CSRF protection, rate limiting, verified email ownership, secure session configuration, malware scanning, backups, retention controls and a clear privacy/removal process. Use only photos that the uploader has permission to share.
#
