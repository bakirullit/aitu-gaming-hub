<template>
  <div class="admin-shell">
    <!-- LEFT SIDEBAR -->
    <aside class="admin-sidebar" :class="{ 'collapsed': isCollapsed, 'mobile-open': isMobileOpen }">
      <!-- Sidebar Header / Brand -->
      <div class="sidebar-header">
        <router-link to="/admin/dashboard" class="brand">
          <img src="/logo.png" alt="AITU Gaming" class="brand-logo" />
          <div class="brand-info" v-show="!isCollapsed">
            <span class="brand-title">AITU GAMING</span>
            <span class="brand-badge">ADMIN CONSOLE</span>
          </div>
        </router-link>
        <button
          class="btn-collapse"
          @click="toggleCollapse"
          :title="isCollapsed ? 'Развернуть меню' : 'Свернуть меню'"
        >
          <ChevronRight v-if="isCollapsed" :size="15" />
          <ChevronLeft v-else :size="15" />
        </button>
      </div>

      <!-- Navigation Sections -->
      <nav class="sidebar-nav custom-scroll">
        <div class="nav-section">
          <div class="section-heading" v-show="!isCollapsed">ОБЗОР</div>
          <router-link
            to="/admin/dashboard"
            class="nav-link"
            active-class="active"
            :title="isCollapsed ? 'Дашборд' : ''"
            @click="closeMobile"
          >
            <BarChart3 class="nav-icon" :size="17" />
            <span class="nav-text" v-show="!isCollapsed">Дашборд</span>
          </router-link>
        </div>

        <div class="nav-section">
          <div class="section-heading" v-show="!isCollapsed">КИБЕРСПОРТ</div>

          <router-link
            to="/admin/tournaments"
            class="nav-link"
            active-class="active"
            :title="isCollapsed ? 'Турниры и заявки' : ''"
            @click="closeMobile"
          >
            <Trophy class="nav-icon" :size="17" />
            <span class="nav-text" v-show="!isCollapsed">Турниры и заявки</span>
          </router-link>

          <router-link
            to="/admin/disciplines"
            class="nav-link"
            active-class="active"
            :title="isCollapsed ? 'Дисциплины' : ''"
            @click="closeMobile"
          >
            <Gamepad2 class="nav-icon" :size="17" />
            <span class="nav-text" v-show="!isCollapsed">Дисциплины</span>
          </router-link>

          <router-link
            to="/admin"
            class="nav-link"
            :class="{ active: $route.path === '/admin' }"
            :title="isCollapsed ? 'Участники и Staff' : ''"
            @click="closeMobile"
          >
            <Users class="nav-icon" :size="17" />
            <span class="nav-text" v-show="!isCollapsed">Участники и Staff</span>
          </router-link>

          <router-link
            to="/admin/chats"
            class="nav-link"
            active-class="active"
            :title="isCollapsed ? 'Telegram чаты' : ''"
            @click="closeMobile"
          >
            <MessageSquare class="nav-icon" :size="17" />
            <span class="nav-text" v-show="!isCollapsed">Telegram чаты</span>
          </router-link>
        </div>

        <div class="nav-section">
          <div class="section-heading" v-show="!isCollapsed">СЕРВИСЫ ХАБА</div>

          <router-link
            to="/admin/helpdesk"
            class="nav-link"
            active-class="active"
            :title="isCollapsed ? 'Тикеты поддержки' : ''"
            @click="closeMobile"
          >
            <LifeBuoy class="nav-icon" :size="17" />
            <span class="nav-text" v-show="!isCollapsed">Тикеты поддержки</span>
          </router-link>

          <router-link
            to="/admin/minecraft"
            class="nav-link"
            active-class="active"
            :title="isCollapsed ? 'Minecraft сервер' : ''"
            @click="closeMobile"
          >
            <Server class="nav-icon" :size="17" />
            <span class="nav-text" v-show="!isCollapsed">Minecraft сервер</span>
          </router-link>

          <router-link
            to="/admin/broadcast"
            class="nav-link"
            active-class="active"
            :title="isCollapsed ? 'Рассылка анонсов' : ''"
            @click="closeMobile"
          >
            <Megaphone class="nav-icon" :size="17" />
            <span class="nav-text" v-show="!isCollapsed">Рассылка анонсов</span>
          </router-link>

          <router-link
            to="/admin/lootbox"
            class="nav-link"
            active-class="active"
            :title="isCollapsed ? 'Mystery Box Staff' : ''"
            @click="closeMobile"
          >
            <Package class="nav-icon" :size="17" />
            <span class="nav-text" v-show="!isCollapsed">Mystery Box Staff</span>
          </router-link>
        </div>

        <div class="nav-section">
          <div class="section-heading" v-show="!isCollapsed">СИСТЕМА</div>

          <router-link
            to="/admin/logs"
            class="nav-link"
            active-class="active"
            :title="isCollapsed ? 'Аудит и здоровье' : ''"
            @click="closeMobile"
          >
            <ShieldCheck class="nav-icon" :size="17" />
            <span class="nav-text" v-show="!isCollapsed">Аудит и здоровье</span>
          </router-link>

          <router-link
            to="/admin/settings"
            class="nav-link"
            active-class="active"
            :title="isCollapsed ? 'Настройки хаба' : ''"
            @click="closeMobile"
          >
            <Settings class="nav-icon" :size="17" />
            <span class="nav-text" v-show="!isCollapsed">Настройки хаба</span>
          </router-link>
        </div>
      </nav>

      <!-- Sidebar Footer -->
      <div class="sidebar-footer">
        <a
          href="/tournaments"
          target="_blank"
          class="btn-public-link"
          :title="isCollapsed ? 'Публичный сайт' : ''"
        >
          <Globe :size="15" />
          <span class="public-text" v-show="!isCollapsed">Публичный сайт</span>
          <ArrowUpRight class="public-arrow" :size="14" v-show="!isCollapsed" />
        </a>

        <div class="user-snippet">
          <div class="user-avatar">{{ userInitial }}</div>
          <div class="user-meta" v-show="!isCollapsed">
            <span class="user-name">{{ userName }}</span>
            <span class="user-role">{{ roleName }}</span>
          </div>
          <button
            @click="logout"
            class="btn-logout"
            :title="`Выйти (${userName})`"
          >
            <LogOut :size="16" />
          </button>
        </div>
      </div>
    </aside>

    <!-- MOBILE OVERLAY BACKDROP -->
    <div
      v-if="isMobileOpen"
      class="sidebar-backdrop"
      @click="isMobileOpen = false"
    ></div>

    <!-- MAIN APP CANVAS -->
    <div class="admin-main-wrap" :class="{ 'expanded': isCollapsed }">
      <header class="admin-topbar">
        <div class="topbar-left">
          <button class="mobile-menu-btn" @click="isMobileOpen = !isMobileOpen" aria-label="Menu">
            <Menu :size="20" />
          </button>

          <div class="breadcrumb">
            <span class="bc-root">ADMIN</span>
            <span class="bc-sep">/</span>
            <span class="bc-current">{{ currentRouteTitle }}</span>
          </div>
        </div>

        <div class="topbar-right">
          <div class="health-pill" title="Система подключена">
            <span class="status-dot"></span>
            <span class="health-label">ONLINE</span>
          </div>

          <div class="admin-profile-pill">
            <span class="pill-name">{{ userName }}</span>
            <span class="pill-tag">{{ roleBadge }}</span>
          </div>
        </div>
      </header>

      <main class="admin-body">
        <router-view />
      </main>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { isUserAdmin } from '../utils/auth'
import {
  BarChart3,
  Trophy,
  Gamepad2,
  Users,
  MessageSquare,
  LifeBuoy,
  Server,
  Megaphone,
  Package,
  ShieldCheck,
  Settings,
  Globe,
  ArrowUpRight,
  LogOut,
  Menu,
  ChevronLeft,
  ChevronRight,
} from 'lucide-vue-next'

const route = useRoute()
const router = useRouter()

const isCollapsed = ref(false)
const isMobileOpen = ref(false)
const currentUser = ref(null)

const toggleCollapse = () => {
  isCollapsed.value = !isCollapsed.value
}

const closeMobile = () => {
  isMobileOpen.value = false
}

onMounted(() => {
  try {
    const raw = localStorage.getItem('user')
    if (raw) currentUser.value = JSON.parse(raw)
  } catch {
    currentUser.value = null
  }
  if (!isUserAdmin(currentUser.value)) {
    router.replace('/')
  }
})

const userName = computed(() => {
  if (!currentUser.value) return 'Admin'
  return currentUser.value.first_name || currentUser.value.username || 'Admin'
})

const userInitial = computed(() => {
  const name = userName.value
  return name ? name.charAt(0).toUpperCase() : 'A'
})

const roleName = computed(() => {
  const role = currentUser.value?.role || 'head_admin'
  const mapping = {
    head_admin: 'Head Admin',
    discipline_admin: 'Discipline Curator',
    admin: 'Administrator',
    staff: 'Club Staff',
  }
  return mapping[role] || 'Administrator'
})

const roleBadge = computed(() => {
  const role = currentUser.value?.role || 'head_admin'
  if (role === 'head_admin') return 'LEAD'
  if (role === 'discipline_admin') return 'CURATOR'
  return 'STAFF'
})

const currentRouteTitle = computed(() => {
  const path = route.path
  if (path.includes('/admin/dashboard')) return 'Дашборд'
  if (path.includes('/admin/tournaments')) return 'Турниры и модерация'
  if (path.includes('/admin/disciplines')) return 'Дисциплины клуба'
  if (path.includes('/admin/helpdesk')) return 'Служба поддержки'
  if (path.includes('/admin/minecraft')) return 'Minecraft сервер'
  if (path.includes('/admin/chats')) return 'Telegram чаты'
  if (path.includes('/admin/broadcast')) return 'Рассылка анонсов'
  if (path.includes('/admin/lootbox')) return 'Mystery Box Staff'
  if (path.includes('/admin/logs')) return 'Аудит и здоровье'
  if (path.includes('/admin/settings')) return 'Настройки хаба'
  if (path === '/admin') return 'Участники и роли'
  return 'Панель управления'
})

const logout = () => {
  localStorage.removeItem('access_token')
  localStorage.removeItem('user')
  window.dispatchEvent(new Event('auth-changed'))
  router.push('/login')
}
</script>

<style scoped>
.admin-shell {
  display: flex;
  min-height: 100vh;
  background-color: var(--bg-color);
  color: var(--text-primary);
  overflow-x: hidden;
}

.admin-sidebar {
  width: 256px;
  min-width: 256px;
  height: 100vh;
  position: sticky;
  top: 0;
  background: var(--surface-bg);
  border-right: 1px solid var(--surface-border);
  display: flex;
  flex-direction: column;
  z-index: 90;
  transition: width 150ms ease, min-width 150ms ease;
}

.admin-sidebar.collapsed {
  width: 72px;
  min-width: 72px;
}

.sidebar-header {
  height: 60px;
  padding: 0 14px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  border-bottom: 1px solid var(--surface-border);
}

.brand {
  display: flex;
  align-items: center;
  gap: 10px;
  overflow: hidden;
}

.brand-logo {
  width: 30px;
  height: 30px;
  border-radius: var(--radius-sm);
  object-fit: contain;
  flex-shrink: 0;
}

.brand-info {
  display: flex;
  flex-direction: column;
  white-space: nowrap;
}

.brand-title {
  font-family: var(--font-display);
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 0.04em;
  color: var(--text-primary);
}

.brand-badge {
  font-family: var(--font-mono);
  font-size: 10px;
  font-weight: 600;
  color: var(--accent);
  letter-spacing: 0.08em;
}

.btn-collapse {
  background: var(--surface-hover);
  border: 1px solid var(--surface-border);
  color: var(--text-secondary);
  width: 26px;
  height: 26px;
  border-radius: var(--radius-sm);
  display: flex;
  align-items: center;
  justify-content: center;
  transition: color 150ms ease, border-color 150ms ease;
  flex-shrink: 0;
}

.btn-collapse:hover {
  color: var(--accent);
  border-color: var(--accent-border);
}

.sidebar-nav {
  flex: 1;
  padding: 14px 10px;
  overflow-y: auto;
  overflow-x: hidden;
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.nav-section {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.section-heading {
  font-family: var(--font-mono);
  font-size: 10px;
  font-weight: 700;
  color: var(--text-muted);
  letter-spacing: 0.1em;
  padding: 0 10px 6px;
  text-transform: uppercase;
}

.nav-link {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 10px;
  border-radius: var(--radius-sm);
  color: var(--text-secondary);
  font-size: 13px;
  font-weight: 500;
  transition: color 150ms ease, background 150ms ease;
  white-space: nowrap;
  border-left: 2px solid transparent;
}

.nav-link:hover {
  color: var(--text-primary);
  background: var(--surface-hover);
}

.nav-link.active {
  color: var(--text-primary);
  background: var(--accent-subtle);
  border-left-color: var(--accent);
  font-weight: 600;
}

.nav-link.active .nav-icon {
  color: var(--accent);
}

.nav-icon {
  flex-shrink: 0;
}

.sidebar-footer {
  padding: 12px 10px;
  border-top: 1px solid var(--surface-border);
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.btn-public-link {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 7px 10px;
  border-radius: var(--radius-sm);
  background: var(--surface-hover);
  border: 1px solid var(--surface-border);
  color: var(--text-secondary);
  font-size: 12px;
  font-weight: 600;
  transition: color 150ms ease, border-color 150ms ease;
}

.btn-public-link:hover {
  color: var(--text-primary);
  border-color: var(--accent-border);
}

.public-arrow {
  margin-left: auto;
}

.user-snippet {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 6px 8px;
  border-radius: var(--radius-sm);
  background: var(--bg-color);
  border: 1px solid var(--surface-border);
}

.user-avatar {
  width: 30px;
  height: 30px;
  border-radius: var(--radius-sm);
  background: var(--accent);
  color: #ffffff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-family: var(--font-mono);
  font-weight: 700;
  font-size: 13px;
  flex-shrink: 0;
}

.user-meta {
  display: flex;
  flex-direction: column;
  min-width: 0;
  flex: 1;
}

.user-name {
  font-size: 12px;
  font-weight: 600;
  color: var(--text-primary);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.user-role {
  font-family: var(--font-mono);
  font-size: 10px;
  color: var(--text-muted);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.btn-logout {
  color: var(--text-muted);
  padding: 5px;
  border-radius: var(--radius-sm);
  display: flex;
  align-items: center;
  justify-content: center;
  transition: color 150ms ease, background 150ms ease;
  flex-shrink: 0;
}

.btn-logout:hover {
  color: var(--danger);
  background: var(--danger-subtle);
}

.admin-main-wrap {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  background: var(--bg-color);
}

.admin-topbar {
  height: 60px;
  padding: 0 24px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  border-bottom: 1px solid var(--surface-border);
  background: rgba(11, 13, 16, 0.94);
  backdrop-filter: blur(8px);
  position: sticky;
  top: 0;
  z-index: 40;
}

.topbar-left {
  display: flex;
  align-items: center;
  gap: 12px;
}

.mobile-menu-btn {
  display: none;
  color: var(--text-secondary);
}

.breadcrumb {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
}

.bc-root {
  font-family: var(--font-mono);
  font-size: 11px;
  color: var(--text-muted);
  font-weight: 600;
  letter-spacing: 0.08em;
}

.bc-sep {
  color: var(--surface-border-hover);
}

.bc-current {
  color: var(--text-primary);
  font-weight: 600;
}

.topbar-right {
  display: flex;
  align-items: center;
  gap: 10px;
}

.health-pill {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 4px 10px;
  background: var(--success-subtle);
  border: 1px solid rgba(16, 185, 129, 0.25);
  border-radius: var(--radius-sm);
  font-family: var(--font-mono);
  font-size: 11px;
  color: var(--success);
  font-weight: 600;
}

.status-dot {
  width: 6px;
  height: 6px;
  border-radius: 2px;
  background: var(--success);
}

.admin-profile-pill {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 4px 10px;
  background: var(--surface-bg);
  border: 1px solid var(--surface-border);
  border-radius: var(--radius-sm);
}

.pill-name {
  font-size: 12px;
  font-weight: 600;
  color: var(--text-primary);
}

.pill-tag {
  font-family: var(--font-mono);
  font-size: 10px;
  font-weight: 700;
  padding: 2px 5px;
  background: var(--accent-subtle);
  color: var(--accent);
  border-radius: 3px;
}

.admin-body {
  flex: 1;
  min-height: calc(100vh - 60px);
  overflow-y: auto;
}

@media (max-width: 1024px) {
  .mobile-menu-btn {
    display: flex;
    align-items: center;
  }

  .admin-sidebar {
    position: fixed;
    top: 0;
    left: 0;
    bottom: 0;
    transform: translateX(-100%);
    transition: transform 150ms ease;
  }

  .admin-sidebar.mobile-open {
    transform: translateX(0);
  }

  .sidebar-backdrop {
    position: fixed;
    inset: 0;
    background: rgba(5, 7, 10, 0.78);
    z-index: 85;
  }

  .btn-collapse {
    display: none;
  }
}
</style>
