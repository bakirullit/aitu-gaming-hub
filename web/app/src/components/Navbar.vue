<template>
  <header class="public-navbar">
    <div class="nav-container">
      <!-- Brand Logo -->
      <router-link to="/" class="brand">
        <img src="/logo.png" alt="AITU Gaming" class="brand-img" />
        <div class="brand-text">
          <span class="brand-name">AITU Gaming</span>
          <span class="brand-tag">Hub</span>
        </div>
      </router-link>

      <!-- Desktop Navigation Links -->
      <nav class="nav-links">
        <router-link to="/" class="nav-link" active-class="active" exact>
          <svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor">
            <path d="M10 20v-6h4v6h5v-8h3L12 3 2 12h3v8z"/>
          </svg>
          <span>Главная</span>
        </router-link>

        <router-link to="/tournaments" class="nav-link" active-class="active">
          <svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor">
            <path d="M19 5h-2V3H7v2H5c-1.1 0-2 .9-2 2v1c0 2.55 1.92 4.63 4.39 4.94A5.01 5.01 0 0011 15.9V19H7v2h10v-2h-4v-3.1c1.8-.46 3.16-1.92 3.61-3.96C19.08 11.63 21 9.55 21 8V7c0-1.1-.9-2-2-2zM5 8V7h2v3.82C5.84 10.4 5 9.3 5 8zm14 0c0 1.3-.84 2.4-2 2.82V7h2v1z"/>
          </svg>
          <span>Турниры</span>
          <span class="live-indicator">LIVE</span>
        </router-link>

        <router-link to="/about" class="nav-link" active-class="active">
          <svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor">
            <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm1 15h-2v-6h2v6zm0-8h-2V7h2v2z"/>
          </svg>
          <span>О клубе</span>
        </router-link>

        <router-link to="/lootbox" class="nav-link" active-class="active">
          <svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor">
            <path d="M20 6h-2.18c.11-.31.18-.65.18-1 0-1.66-1.34-3-3-3-1.05 0-1.96.54-2.5 1.35l-.5.67-.5-.68C10.96 2.54 10.05 2 9 2 7.34 2 6 3.34 6 5c0 .35.07.69.18 1H4c-1.11 0-1.99.89-1.99 2L2 19c0 1.11.89 2 2 2h16c1.11 0 2-.89 2-2V8c0-1.11-.89-2-2-2zm-5-2c.55 0 1 .45 1 1s-.45 1-1 1-1-.45-1-1 .45-1 1-1zM9 4c.55 0 1 .45 1 1s-.45 1-1 1-1-.45-1-1 .45-1 1-1zm11 15H4v-2h16v2zm0-5H4V8h5.08L7 10.83 8.62 12 11 8.76V8h2v.76L15.38 12 17 10.83 14.92 8H20v6z"/>
          </svg>
          <span>Staff Box</span>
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
          <svg viewBox="0 0 24 24" width="15" height="15" fill="currentColor">
            <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm4.64 6.8c-.15 1.58-.8 5.42-1.13 7.19-.14.75-.42 1-.68 1.03-.58.05-1.02-.38-1.58-.75-.88-.58-1.38-.94-2.23-1.5-.99-.65-.35-1.01.22-1.59.15-.15 2.71-2.48 2.76-2.69a.2.2 0 00-.05-.18c-.06-.05-.14-.03-.21-.02-.09.02-1.49.95-4.22 2.79-.4.27-.76.41-1.08.4-.36-.01-1.04-.2-1.55-.37-.63-.2-1.12-.31-1.08-.66.02-.18.27-.36.75-.55 2.92-1.27 4.86-2.11 5.83-2.51 2.78-1.16 3.35-1.36 3.73-1.36.08 0 .27.02.39.12.1.08.13.19.14.27-.01.06.01.24 0 .38z"/>
          </svg>
          <span>Telegram Бот</span>
        </a>

        <div v-if="isAuthenticated" class="user-pill">
          <router-link to="/admin" class="btn-admin-link">
            <span>Админка</span>
          </router-link>
          <button @click="logout" class="btn-logout" title="Выйти">
            <svg viewBox="0 0 24 24" width="14" height="14" fill="currentColor">
              <path d="M17 7l-1.41 1.41L18.17 11H8v2h10.17l-2.58 2.58L17 17l5-5zM4 5h8V3H4c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h8v-2H4V5z"/>
            </svg>
          </button>
        </div>
        <router-link v-else to="/login" class="btn-signin">
          <span>Войти</span>
        </router-link>

        <!-- Mobile Toggle Button -->
        <button class="btn-burger" @click="mobileMenuOpen = !mobileMenuOpen" aria-label="Toggle Menu">
          <svg v-if="!mobileMenuOpen" viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2">
            <line x1="3" y1="12" x2="21" y2="12"></line>
            <line x1="3" y1="6" x2="21" y2="6"></line>
            <line x1="3" y1="18" x2="21" y2="18"></line>
          </svg>
          <svg v-else viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2">
            <line x1="18" y1="6" x2="6" y2="18"></line>
            <line x1="6" y1="6" x2="18" y2="18"></line>
          </svg>
        </button>
      </div>
    </div>

    <!-- Mobile Drawer Menu -->
    <transition name="drawer">
      <div v-if="mobileMenuOpen" class="mobile-drawer">
        <router-link to="/" class="mobile-link" @click="mobileMenuOpen = false">
          <span>🏠 Главная</span>
        </router-link>
        <router-link to="/tournaments" class="mobile-link" @click="mobileMenuOpen = false">
          <span>🏆 Турниры</span>
        </router-link>
        <router-link to="/about" class="mobile-link" @click="mobileMenuOpen = false">
          <span>ℹ️ О клубе</span>
        </router-link>
        <router-link to="/lootbox" class="mobile-link" @click="mobileMenuOpen = false">
          <span>🎁 Staff Reveal Box</span>
        </router-link>
        <div class="mobile-divider"></div>
        <a href="https://t.me/aitu_gaming_bot" target="_blank" class="mobile-link highlight" @click="mobileMenuOpen = false">
          <span>🤖 Открыть Telegram Бота</span>
        </a>
        <router-link v-if="isAuthenticated" to="/admin" class="mobile-link" @click="mobileMenuOpen = false">
          <span>⚙️ Панель управления</span>
        </router-link>
        <router-link v-else to="/login" class="mobile-link" @click="mobileMenuOpen = false">
          <span>🔐 Вход для организаторов</span>
        </router-link>
      </div>
    </transition>
  </header>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const mobileMenuOpen = ref(false)
const isAuthenticated = ref(!!localStorage.getItem('access_token'))

const updateAuth = () => {
  isAuthenticated.value = !!localStorage.getItem('access_token')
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
  background: rgba(10, 13, 20, 0.88);
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
  border-bottom: 1px solid rgba(255, 255, 255, 0.07);
  width: 100%;
}

.nav-container {
  max-width: 1280px;
  margin: 0 auto;
  padding: 0 24px;
  height: 68px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
}

/* Brand */
.brand {
  display: flex;
  align-items: center;
  gap: 12px;
  text-decoration: none;
  cursor: pointer;
}

.brand-img {
  height: 38px;
  width: auto;
  object-fit: contain;
}

.brand-text {
  display: flex;
  align-items: center;
  gap: 6px;
}

.brand-name {
  font-size: 18px;
  font-weight: 800;
  letter-spacing: -0.3px;
  color: #ffffff;
}

.brand-tag {
  font-size: 10px;
  font-weight: 800;
  text-transform: uppercase;
  background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
  color: #ffffff;
  padding: 2px 7px;
  border-radius: 6px;
  letter-spacing: 0.5px;
  box-shadow: 0 0 12px rgba(239, 68, 68, 0.4);
}

/* Links */
.nav-links {
  display: flex;
  align-items: center;
  gap: 6px;
}

.nav-link {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 14px;
  border-radius: 10px;
  font-size: 14px;
  font-weight: 600;
  color: #94a3b8;
  text-decoration: none;
  transition: all 0.2s ease;
  position: relative;
}

.nav-link:hover {
  color: #ffffff;
  background: rgba(255, 255, 255, 0.05);
}

.nav-link.active {
  color: #ffffff;
  background: rgba(239, 68, 68, 0.12);
  border: 1px solid rgba(239, 68, 68, 0.25);
  box-shadow: 0 0 15px rgba(239, 68, 68, 0.15);
}

.nav-link.active svg {
  color: #ef4444;
}

.live-indicator {
  font-size: 9px;
  font-weight: 800;
  color: #ef4444;
  background: rgba(239, 68, 68, 0.15);
  border: 1px solid rgba(239, 68, 68, 0.35);
  padding: 1px 5px;
  border-radius: 4px;
  animation: pulse 1.8s infinite;
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.4; }
}

/* Actions */
.nav-actions {
  display: flex;
  align-items: center;
  gap: 12px;
}

.btn-telegram {
  display: flex;
  align-items: center;
  gap: 7px;
  background: rgba(56, 189, 248, 0.1);
  color: #38bdf8;
  border: 1px solid rgba(56, 189, 248, 0.25);
  padding: 8px 14px;
  border-radius: 10px;
  font-size: 13.5px;
  font-weight: 600;
  text-decoration: none;
  transition: all 0.2s ease;
}

.btn-telegram:hover {
  background: rgba(56, 189, 248, 0.2);
  border-color: rgba(56, 189, 248, 0.45);
  box-shadow: 0 0 15px rgba(56, 189, 248, 0.2);
  transform: translateY(-1px);
}

.btn-signin {
  padding: 8px 16px;
  font-size: 13.5px;
  font-weight: 600;
  color: #ffffff;
  background: rgba(255, 255, 255, 0.08);
  border: 1px solid rgba(255, 255, 255, 0.12);
  border-radius: 10px;
  text-decoration: none;
  transition: all 0.2s ease;
}

.btn-signin:hover {
  background: rgba(255, 255, 255, 0.14);
  color: #ffffff;
}

.user-pill {
  display: flex;
  align-items: center;
  gap: 6px;
  background: rgba(239, 68, 68, 0.08);
  border: 1px solid rgba(239, 68, 68, 0.25);
  border-radius: 10px;
  padding: 4px;
}

.btn-admin-link {
  padding: 5px 12px;
  font-size: 13px;
  font-weight: 700;
  color: #ef4444;
  text-decoration: none;
  border-radius: 6px;
}

.btn-admin-link:hover {
  background: rgba(239, 68, 68, 0.15);
}

.btn-logout {
  padding: 5px 8px;
  color: #94a3b8;
  border-radius: 6px;
  display: flex;
  align-items: center;
  transition: color 0.2s;
}

.btn-logout:hover {
  color: #ef4444;
  background: rgba(255, 255, 255, 0.05);
}

.btn-burger {
  display: none;
  padding: 8px;
  color: #cbd5e1;
  background: none;
  border: none;
  cursor: pointer;
}

/* Mobile Drawer */
.mobile-drawer {
  display: flex;
  flex-direction: column;
  background: #0f1422;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
  padding: 16px 24px;
  gap: 12px;
}

.mobile-link {
  font-size: 15px;
  font-weight: 600;
  color: #cbd5e1;
  text-decoration: none;
  padding: 8px 0;
}

.mobile-link.highlight {
  color: #38bdf8;
}

.mobile-divider {
  height: 1px;
  background: rgba(255, 255, 255, 0.07);
  margin: 4px 0;
}

/* Responsive */
@media (max-width: 900px) {
  .nav-links {
    display: none;
  }
  .btn-burger {
    display: block;
  }
  .btn-telegram {
    display: none;
  }
}
</style>
