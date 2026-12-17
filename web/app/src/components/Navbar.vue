<template>
  <header class="public-navbar" :class="{ open: mobileMenuOpen }">
    <div class="nav-container">
      <router-link to="/" class="brand" aria-label="AITU Gaming — на главную">
        <img src="/logo.png" alt="AITU Gaming" class="brand-img" />
      </router-link>

      <nav class="nav-links" aria-label="Основная навигация">
        <router-link to="/" class="nav-link" active-class="" exact-active-class="active">Главная</router-link>
        <router-link to="/tournaments" class="nav-link" active-class="active">
          <span>Турниры</span>
          <span class="live-indicator"><i class="pixel-heart beat"></i>Live</span>
        </router-link>
        <router-link to="/about" class="nav-link" active-class="active">О клубе</router-link>
      </nav>

      <div class="nav-actions">
        <a
          href="https://t.me/aitu_gaming_bot"
          target="_blank"
          rel="noopener noreferrer"
          class="btn-telegram"
        >
          <Send :size="15" />
          <span>Telegram-бот</span>
        </a>

        <div v-if="isAuthenticated" class="user-pill">
          <router-link v-if="isAdmin" to="/admin" class="btn-admin-link">
            <Shield :size="15" />
            <span>Админка</span>
          </router-link>
          <button @click="logout" class="btn-logout" title="Выйти" aria-label="Выйти">
            <LogOut :size="15" />
          </button>
        </div>
        <router-link v-else to="/login" class="btn-signin">Войти</router-link>

        <button
          class="btn-burger"
          @click="mobileMenuOpen = !mobileMenuOpen"
          :aria-expanded="mobileMenuOpen"
          aria-label="Открыть меню"
        >
          <Menu v-if="!mobileMenuOpen" :size="22" />
          <X v-else :size="22" />
        </button>
      </div>
    </div>

    <transition name="drawer">
      <div v-if="mobileMenuOpen" class="mobile-drawer">
        <router-link to="/" class="mobile-link" @click="mobileMenuOpen = false">
          <Home :size="18" />
          <span>Главная</span>
        </router-link>
        <router-link to="/tournaments" class="mobile-link" @click="mobileMenuOpen = false">
          <Trophy :size="18" />
          <span>Турниры</span>
        </router-link>
        <router-link to="/about" class="mobile-link" @click="mobileMenuOpen = false">
          <Info :size="18" />
          <span>О клубе</span>
        </router-link>
        <div class="mobile-divider"></div>
        <a href="https://t.me/aitu_gaming_bot" target="_blank" rel="noopener noreferrer" class="mobile-link highlight" @click="mobileMenuOpen = false">
          <Send :size="18" />
          <span>Telegram-бот</span>
        </a>
        <router-link v-if="isAuthenticated && isAdmin" to="/admin" class="mobile-link" @click="mobileMenuOpen = false">
          <Shield :size="18" />
          <span>Панель управления</span>
        </router-link>
        <router-link v-else-if="!isAuthenticated" to="/login" class="mobile-link" @click="mobileMenuOpen = false">
          <KeyRound :size="18" />
          <span>Вход для организаторов</span>
        </router-link>
      </div>
    </transition>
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
  background: rgba(var(--ink-rgb), 0.92);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  border-bottom: 1px solid var(--surface-border);
  padding-top: var(--sat);
}

.nav-container {
  max-width: 1280px;
  margin: 0 auto;
  height: 68px;
  padding: 0 clamp(1rem, 4vw, 2.5rem);
  display: flex;
  align-items: center;
  gap: 2.5rem;
}

.brand {
  display: flex;
  align-items: center;
  flex-shrink: 0;
}

.brand-img {
  height: 40px;
  width: auto;
  display: block;
}

.nav-links {
  display: flex;
  align-items: stretch;
  height: 100%;
  gap: 0.25rem;
}

.nav-link {
  position: relative;
  display: inline-flex;
  align-items: center;
  gap: 0.6rem;
  padding: 0 0.9rem;
  font-size: 0.95rem;
  font-weight: 500;
  color: var(--text-secondary);
  transition: color 0.2s ease;
}

.nav-link::after {
  content: "";
  position: absolute;
  left: 0.9rem;
  right: 0.9rem;
  bottom: -1px;
  height: 3px;
  background: var(--signal);
  transform: scaleX(0);
  transform-origin: left;
  transition: transform 0.35s var(--ease-wipe);
}

.nav-link:hover {
  color: var(--chalk);
}

.nav-link.active {
  color: var(--chalk);
}

.nav-link.active::after,
.nav-link:hover::after {
  transform: scaleX(1);
}

.live-indicator {
  display: inline-flex;
  align-items: center;
  gap: 0.35rem;
  font-size: 0.72rem;
  font-weight: 700;
  color: var(--signal-hot);
}

.nav-actions {
  margin-left: auto;
  display: flex;
  align-items: center;
  gap: 0.6rem;
}

.btn-telegram,
.btn-admin-link {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  height: 40px;
  padding: 0 1rem;
  font-size: 0.9rem;
  font-weight: 500;
  color: var(--chalk);
  box-shadow: inset 0 0 0 1px var(--ink-500);
  transition: box-shadow 0.2s ease;
}

.btn-telegram:hover,
.btn-admin-link:hover {
  box-shadow: inset 0 0 0 1px var(--chalk-dim), inset 3px 0 0 var(--signal);
}

.btn-signin {
  display: inline-flex;
  align-items: center;
  height: 40px;
  padding: 0 1.4rem 0 1.1rem;
  font-size: 0.9rem;
  font-weight: 600;
  color: #fff;
  background-image: linear-gradient(90deg, var(--chalk) 0 50%, var(--signal) 50% 100%);
  background-size: 205% 100%;
  background-position: 100% 0;
  clip-path: polygon(0 0, 100% 0, calc(100% - 9px) 100%, 0 100%);
  transition: background-position 0.35s var(--ease-wipe), color 0.25s ease;
}

.btn-signin:hover {
  background-position: 0 0;
  color: var(--ink-900);
}

.user-pill {
  display: flex;
  align-items: center;
  gap: 0.4rem;
}

.btn-logout {
  width: 40px;
  height: 40px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  color: var(--text-secondary);
  box-shadow: inset 0 0 0 1px var(--ink-600);
  transition: color 0.2s ease, box-shadow 0.2s ease;
}

.btn-logout:hover {
  color: var(--signal-hot);
  box-shadow: inset 0 0 0 1px var(--signal);
}

.btn-burger {
  display: none;
  width: 44px;
  height: 44px;
  align-items: center;
  justify-content: center;
  color: var(--chalk);
}

.mobile-drawer {
  display: flex;
  flex-direction: column;
  padding: 0.5rem clamp(1rem, 4vw, 2.5rem) 1.25rem;
  border-top: 1px solid var(--surface-border);
  background: var(--ink-900);
}

.mobile-link {
  display: flex;
  align-items: center;
  gap: 0.85rem;
  padding: 0.95rem 0.25rem;
  font-family: var(--font-display);
  font-size: 1.6rem;
  font-weight: 800;
  text-transform: uppercase;
  color: var(--chalk);
  border-bottom: 1px solid var(--surface-border);
}

.mobile-link svg {
  color: var(--text-muted);
}

.mobile-link.router-link-exact-active svg,
.mobile-link.highlight svg {
  color: var(--signal);
}

.mobile-divider {
  height: 0.75rem;
}

.drawer-enter-active,
.drawer-leave-active {
  transition: clip-path 0.35s var(--ease-wipe);
}

.drawer-enter-from,
.drawer-leave-to {
  clip-path: inset(0 0 100% 0);
}

.drawer-enter-to,
.drawer-leave-from {
  clip-path: inset(0 0 0 0);
}

@media (max-width: 900px) {
  .nav-links,
  .btn-telegram {
    display: none;
  }

  .btn-burger {
    display: inline-flex;
  }

  .nav-container {
    height: 60px;
    gap: 1rem;
  }

  .brand-img {
    height: 30px;
  }
}

@media (max-width: 420px) {
  .btn-admin-link span {
    display: none;
  }

  .btn-signin {
    padding: 0 1.1rem 0 0.9rem;
  }
}
</style>
