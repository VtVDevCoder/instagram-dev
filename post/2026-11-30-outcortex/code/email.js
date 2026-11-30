// static site, real email (EmailJS)
emailjs.send(cfg.serviceId, cfg.templateId, {
  to_name: name,
  to_email: email,
  project: text,
  portfolio_url: PORT,
  resume_url: CV,
}, { publicKey: cfg.publicKey })
  .then(() => done('Email sent!'))
  .catch(() => showError('Try again.'));
