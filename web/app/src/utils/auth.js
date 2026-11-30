const ADMIN_ROLES = new Set(['head_admin', 'discipline_admin', 'admin', 'staff'])

export function getStoredUser() {
  try {
    const raw = localStorage.getItem('user')
    return raw ? JSON.parse(raw) : null
  } catch {
    return null
  }
}

export function isUserAdmin(user = getStoredUser()) {
  if (!user) return false
  if (user.is_admin === true || user.is_discipline_admin === true) return true
  return ADMIN_ROLES.has(String(user.role || '').toLowerCase())
}

