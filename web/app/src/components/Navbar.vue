<template>
  <header class="public-navbar">
    <div class="nav-container">
      <!-- Brand Logo -->
      <router-link to="/" class="brand">
        <img src="/logo.png" alt="AITU Gaming" class="brand-img" />
        <div class="brand-text">
          <span class="brand-name">AITU GAMING</span>
          <span class="brand-tag">HUB</span>
        </div>
      </router-link>

      <!-- Desktop Navigation Links -->
      <nav class="nav-links">
        <router-link to="/" class="nav-link" active-class="active" exact>
          <Home :size="15" />
          <span>Главная</span>
        </router-link>

        <router-link to="/tournaments" class="nav-link" active-class="active">
          <Trophy :size="15" />
          <span>Турниры</span>
          <span class="live-indicator">LIVE</span>
        </router-link>

        <router-link to="/about" class="nav-link" active-class="active">
          <Info :size="15" />
          <span>О клубе</span>
        </router-link>
      </nav>

      <!-- Right Actions -->
      <div class="nav-actions">
        <a
          href="https://t.me/aitu_gaming_bot"
          target="_blank"
          rel="noopener noreferrer"
          class="btn-telegram"
        >
          <Send :size="14" />
          <span>Telegram Бот</span>
        </a>

        <div v-if="isAuthenticated" class="user-pill">
          <router-link v-if="isAdmin" to="/admin" class="btn-admin-link">
            <Shield :size="14" />
            <span>Админка</span>
          </router-link>
          <button @click="logout" class="btn-logout" title="Выйти">
            <LogOut :size="14" />
          </button>
        </div>
        <router-link v-else to="/login" class="btn-signin">
          <span>Войти</span>
        </router-link>

        <!-- Mobile Toggle Button -->
        <button class="btn-burger" @click="mobileMenuOpen = !mobileMenuOpen" aria-label="Toggle Menu">
          <Menu v-if="!mobileMenuOpen" :size="20" />
          <X v-else :size="20" />
        </button>
      </div>
    </div>

    <!-- Mobile Drawer Menu -->
    <div v-if="mobileMenuOpen" class="mobile-drawer">
      <router-link to="/" class="mobile-link" @click="mobileMenuOpen = false">
        <Home :size="16" />
        <span>Главная</span>
      </router-link>
      <router-link to="/tournaments" class="mobile-link" @click="mobileMenuOpen = false">
        <Trophy :size="16" />
        <span>Турниры</span>
      </router-link>
      <router-link to="/about" class="mobile-link" @click="mobileMenuOpen = false">
        <Info :size="16" />
        <span>О клубе</span>
      </router-link>
      <div class="mobile-divider"></div>
      <a href="https://t.me/aitu_gaming_bot" target="_blank" rel="noopener noreferrer" class="mobile-link highlight" @click="mobileMenuOpen = false">
        <Send :size="16" />
        <span>Telegram Бот</span>
      </a>
      <router-link v-if="isAuthenticated && isAdmin" to="/admin" class="mobile-link" @click="mobileMenuOpen = false">
        <Shield :size="16" />
        <span>Панель управления</span>
      </router-link>
      <router-link v-else-if="!isAuthenticated" to="/login" class="mobile-link" @click="mobileMenuOpen = false">
        <KeyRound :size="16" />
        <span>Вход для организаторов</span>
      </router-link>
    </div>
  </header>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { Home, Trophy, Info, Send, Shield, LogOut, Menu, X, KeyRound } from 'lucide-vue-next'
import { isUserAdmin } from '../utils/auth'

const router = useRouter()
const mobileMenuOpen = ref(false)
const isAuthenticated = ref(!!localStorage.getItem('access_token'))
const isAdmin = ref(isUserAdmin())

const updateAuth = () => {
  isAuthenticated.value = !!localStorage.getItem('access_token')
  isAdmin.value = isAuthenticated.value && isUserAdmin()
}

const logout = () => {
  localStorage.removeItem('access_token')
  localStorage.removeItem('user')
  window.dispatchEvent(new Event('auth-changed'))
  updateAuth()
  router.push('/login')
}

onMounted(() => {
  window.addEventListener('auth-changed', updateAuth)
})

onUnmounted(() => {
  window.removeEventListener('auth-changed', updateAuth)
})
</script>

<style scoped>
.public-navbar {
  position: sticky;
  top: 0;
  z-index: 100;
  background: rgba(11, 13, 16, 0.94);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  border-bottom: 1px solid var(--surface-border);
  width: 100%;
}

.nav-container {
  max-width: 1280px;
  margin: 0 auto;
  padding: 0 24px;
  height: 64px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
}

.brand {
  display: flex;
  align-items: center;
  gap: 10px;
  text-decoration: none;
}

.brand-img {
  height: 32px;
  width: auto;
  object-fit: contain;
}

.brand-text {
  display: flex;
  align-items: center;
  gap: 8px;
}

.brand-name {
  font-family: var(--font-display);
  font-size: 14px;
  font-weight: 700;
  letter-spacing: 0.04em;
  color: var(--text-primary);
}

.brand-tag {
  font-family: var(--font-mono);
  font-size: 10px;
  font-weight: 700;
  text-transform: uppercase;
  background: var(--accent);
  color: #ffffff;
  padding: 2px 6px;
  border-radius: var(--radius-sm);
  letter-spacing: 0.08em;
}

.nav-links {
  display: flex;
  align-items: center;
  gap: 4px;
}

.nav-link {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 12px;
  border-radius: var(--radius-sm);
  font-size: 13px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: var(--text-secondary);
  border: 1px solid transparent;
  transition: color 150ms ease, background 150ms ease, border-color 150ms ease;
}

.nav-link:hover {
  color: var(--text-primary);
  background: var(--surface-hover);
}

.nav-link.active {
  color: var(--text-primary);
  background: var(--accent-subtle);
  border-color: var(--accent-border);
}

.nav-link.active svg {
  color: var(--accent);
}

.live-indicator {
  font-family: var(--font-mono);
  font-size: 9px;
  font-weight: 700;
  color: var(--accent);
  background: var(--accent-subtle);
  border: 1px solid var(--accent-border);
  padding: 1px 5px;
  border-radius: 3px;
}

.nav-actions {
  display: flex;
  align-items: center;
  gap: 10px;
}

.btn-telegram {
  display: flex;
  align-items: center;
  gap: 7px;
  background: var(--surface-bg);
  color: var(--text-primary);
  border: 1px solid var(--surface-border);
  padding: 7px 12px;
  border-radius: var(--radius-sm);
  font-size: 13px;
  font-weight: 600;
  transition: border-color 150ms ease, background 150ms ease;
}

.btn-telegram:hover {
  background: var(--surface-hover);
  border-color: var(--surface-border-hover);
}

.btn-signin {
  padding: 7px 14px;
  font-size: 13px;
  font-weight: 600;
  color: #ffffff;
  background: var(--accent);
  border: 1px solid var(--accent);
  border-radius: var(--radius-sm);
  transition: background 150ms ease;
}

.btn-signin:hover {
  background: var(--accent-hover);
}

.user-pill {
  display: flex;
  align-items: center;
  gap: 4px;
  background: var(--surface-bg);
  border: 1px solid var(--surface-border);
  border-radius: var(--radius-sm);
  padding: 3px;
}

.btn-admin-link {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 4px 10px;
  font-size: 12px;
  font-weight: 600;
  color: var(--accent);
  border-radius: 3px;
  transition: background 150ms ease;
}

.btn-admin-link:hover {
  background: var(--accent-subtle);
}

.btn-logout {
  padding: 5px 7px;
  color: var(--text-secondary);
  border-radius: 3px;
  display: flex;
  align-items: center;
  transition: color 150ms ease, background 150ms ease;
}

.btn-logout:hover {
  color: var(--danger);
  background: var(--surface-hover);
}

.btn-burger {
  display: none;
  padding: 8px;
  color: var(--text-secondary);
}

.mobile-drawer {
  display: flex;
  flex-direction: column;
  background: var(--surface-bg);
  border-bottom: 1px solid var(--surface-border);
  padding: 12px 24px;
  gap: 4px;
}

.mobile-link {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 14px;
  font-weight: 600;
  color: var(--text-secondary);
  padding: 10px 8px;
  border-radius: var(--radius-sm);
}

.mobile-link.highlight {
  color: var(--accent);
}

.mobile-divider {
  height: 1px;
  background: var(--surface-border);
  margin: 4px 0;
}

@media (max-width: 900px) {
  .nav-links,
  .btn-telegram {
    display: none;
  }
  .btn-burger {
    display: flex;
    align-items: center;
  }
}
</style>
