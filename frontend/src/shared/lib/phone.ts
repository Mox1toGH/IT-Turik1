export function formatUkrainianPhone(phone: string | null | undefined): string {
  if (!phone) return '—'

  let digits = phone.replace(/\D/g, '')
  if (digits.startsWith('380')) digits = digits.slice(3)
  else if (digits.startsWith('0')) digits = digits.slice(1)
  else return phone

  if (!/^\d{9}$/.test(digits)) return phone
  return `+380 ${digits.slice(0, 2)} ${digits.slice(2, 5)} ${digits.slice(5, 7)} ${digits.slice(7)}`
}
