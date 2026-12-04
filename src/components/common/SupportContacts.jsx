const email = import.meta.env.VITE_SUPPORT_EMAIL?.trim();
const phone = import.meta.env.VITE_SUPPORT_PHONE?.trim();

export function SupportContacts({ fallback = null }) {
  if (!email && !phone) return fallback;

  return (
    <address className="support-contacts">
      <span>University IT support</span>
      {email && <a href={`mailto:${email}`}>{email}</a>}
      {phone && <a href={`tel:${phone.replace(/[^\d+]/g, '')}`}>{phone}</a>}
    </address>
  );
}
