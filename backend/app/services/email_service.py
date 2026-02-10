def send_email(to_email: str, subject: str, body: str) -> None:
    # Placeholder (Sprint later)
    # In real life: SMTP provider or Mailgun/Sendgrid
    to_email = (to_email or "").strip()
    subject = subject or ""
    body = body or ""
    print(f"[EMAIL] to={to_email} subject={subject}\n{body}")