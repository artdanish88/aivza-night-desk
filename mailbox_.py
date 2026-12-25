"""Reads mail (read-only) and sends one reply, only after a tap. Works with Gmail or any IMAP/SMTP mailbox."""
import email, email.policy, email.utils, imaplib, os, re, smtplib, ssl
from email.message import EmailMessage
E = os.environ.get

def unread(limit=25):
    host, port = E("IMAP_HOST", "imap.gmail.com"), int(E("IMAP_PORT", "993"))
    m = imaplib.IMAP4(host, port) if E("MAIL_PLAIN") == "1" else imaplib.IMAP4_SSL(host, port)
    m.login(E("MAIL_USER"), E("MAIL_PASS")); m.select("INBOX", readonly=True)          # read-only: nothing is deleted or marked
    ids = m.search(None, "UNSEEN")[1][0].split()[-limit:]; out = []
    for i in ids:
        raw = m.fetch(i, "(BODY.PEEK[])")[1][0][1]; g = email.message_from_bytes(raw, policy=email.policy.default)
        name, addr = email.utils.parseaddr(str(g["From"])); b = g.get_body(("plain", "html"))
        text = re.sub(r"<[^>]+>", " ", b.get_content()) if b else ""
        out.append({"id": str(g["Message-ID"]), "name": name or addr, "addr": addr, "subject": str(g["Subject"] or ""), "date": str(g["Date"] or ""), "text": text.strip()[:4000]})
    m.logout(); return out

def send(to, subject, text, reply_to):
    g = EmailMessage(); g["From"], g["To"] = E("MAIL_USER"), to
    g["Subject"] = subject if subject.lower().startswith("re:") else "Re: " + subject
    g["In-Reply-To"] = g["References"] = reply_to; g["Message-ID"] = email.utils.make_msgid(); g["Date"] = email.utils.formatdate(localtime=True); g.set_content(text)
    host, port = E("SMTP_HOST", "smtp.gmail.com"), int(E("SMTP_PORT", "465"))
    with (smtplib.SMTP(host, port) if E("MAIL_PLAIN") == "1" else smtplib.SMTP_SSL(host, port, context=ssl.create_default_context())) as s:
        if E("MAIL_PLAIN") != "1": s.login(E("MAIL_USER"), E("MAIL_PASS"))
        s.send_message(g)
