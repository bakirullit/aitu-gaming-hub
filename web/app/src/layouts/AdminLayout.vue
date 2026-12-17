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
            <span class="brand-badge">Админ-консоль</span>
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
          <div class="section-heading" v-show="!isCollapsed">Обзор</div>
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
          <div class="section-heading" v-show="!isCollapsed">Киберспорт</div>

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
          <div class="section-heading" v-show="!isCollapsed">Сервисы хаба</div>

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
          <div class="section-heading" v-show="!isCollapsed">Система</div>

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
            <span class="bc-root">Админка</span>
            <span class="bc-sep">/</span>
            <span class="bc-current">{{ currentRouteTitle }}</span>
          </div>
        </div>

        <div class="topbar-right">
          <div class="health-pill" title="Система подключена">
            <span class="status-dot"></span>
            <span class="health-label">Онлайн</span>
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

/* ---------- SIDEBAR ---------- */
.admin-sidebar {
  width: 264px;
  min-width: 264px;
  height: 100vh;
  position: sticky;
  top: 0;
  background: var(--ink-950);
  border-right: 1px solid var(--surface-border);
  display: flex;
  flex-direction: column;
  z-index: 90;
  transition: width 0.25s var(--ease-wipe), min-width 0.25s var(--ease-wipe);
}

.admin-sidebar.collapsed {
  width: 72px;
  min-width: 72px;
}

.sidebar-header {
  height: 68px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.5rem;
  padding: 0 0.75rem 0 1rem;
  border-bottom: 1px solid var(--surface-border);
  flex-shrink: 0;
}

.collapsed .sidebar-header {
  flex-direction: column;
  justify-content: center;
  height: auto;
  padding: 0.85rem 0;
  gap: 0.6rem;
}

.brand {
  display: flex;
  align-items: center;
  gap: 0.65rem;
  min-width: 0;
}

.brand-logo {
  height: 34px;
  width: auto;
  flex-shrink: 0;
}

.collapsed .brand-logo {
  height: 26px;
  width: 40px;
  object-fit: cover;
  object-position: left center;
}

.brand-info {
  display: flex;
  flex-direction: column;
  line-height: 1;
  min-width: 0;
}

.brand-title {
  display: none;
}

.brand-badge {
  display: inline-flex;
  align-self: flex-start;
  padding: 0.2rem 0.5rem 0.2rem 0.4rem;
  font-size: 0.68rem;
  font-weight: 700;
  color: #fff;
  background: var(--signal);
  clip-path: polygon(0 0, 100% 0, calc(100% - 6px) 100%, 0 100%);
  white-space: nowrap;
}

.btn-collapse {
  width: 30px;
  height: 30px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  color: var(--text-muted);
  box-shadow: inset 0 0 0 1px var(--ink-700);
  flex-shrink: 0;
  transition: color 0.2s ease, box-shadow 0.2s ease;
}

.btn-collapse:hover {
  color: var(--chalk);
  box-shadow: inset 0 0 0 1px var(--ink-500);
}

.sidebar-nav {
  flex: 1;
  overflow-y: auto;
  overflow-x: hidden;
  padding: 0.75rem 0 1rem;
}

.nav-section {
  padding: 0.25rem 0 0.75rem;
}

.section-heading {
  padding: 0.6rem 1.25rem 0.4rem;
  font-family: var(--font-display);
  font-size: 0.95rem;
  font-weight: 800;
  letter-spacing: 0.02em;
  text-transform: uppercase;
  color: var(--text-muted);
}

.nav-link {
  position: relative;
  display: flex;
  align-items: center;
  gap: 0.8rem;
  height: 40px;
  margin: 1px 0.6rem;
  padding: 0 0.7rem;
  font-size: 0.9rem;
  font-weight: 500;
  color: var(--text-secondary);
  white-space: nowrap;
  transition: color 0.2s ease, background 0.2s ease;
}

.nav-link::before {
  content: "";
  position: absolute;
  left: -0.6rem;
  top: 6px;
  bottom: 6px;
  width: 3px;
  background: var(--signal);
  transform: scaleY(0);
  transition: transform 0.25s var(--ease-wipe);
}

.nav-link:hover {
  color: var(--chalk);
  background: var(--ink-850);
}

.nav-link.active {
  color: var(--ink-900);
  background: var(--chalk);
  font-weight: 600;
}

.nav-link.active::before {
  transform: scaleY(1);
}

.nav-link.active .nav-icon {
  color: var(--signal);
}

.nav-icon {
  flex-shrink: 0;
  color: var(--text-muted);
  transition: color 0.2s ease;
}

.nav-link:hover .nav-icon {
  color: var(--chalk);
}

.collapsed .nav-link {
  justify-content: center;
  padding: 0;
}

.nav-text {
  overflow: hidden;
  text-overflow: ellipsis;
}

.sidebar-footer {
  flex-shrink: 0;
  border-top: 1px solid var(--surface-border);
  padding: 0.75rem;
  display: flex;
  flex-direction: column;
  gap: 0.6rem;
}

.btn-public-link {
  display: flex;
  align-items: center;
  gap: 0.65rem;
  height: 38px;
  padding: 0 0.7rem;
  font-size: 0.86rem;
  color: var(--text-secondary);
  box-shadow: inset 0 0 0 1px var(--ink-700);
  transition: color 0.2s ease, box-shadow 0.2s ease;
}

.collapsed .btn-public-link {
  justify-content: center;
  padding: 0;
}

.btn-public-link:hover {
  color: var(--chalk);
  box-shadow: inset 0 0 0 1px var(--ink-500), inset 3px 0 0 var(--signal);
}

.public-text {
  flex: 1;
}

.public-arrow {
  color: var(--text-muted);
}

.user-snippet {
  display: flex;
  align-items: center;
  gap: 0.65rem;
  padding: 0.25rem 0.1rem;
}

.collapsed .user-snippet {
  flex-direction: column;
}

.user-avatar {
  width: 36px;
  height: 36px;
  flex-shrink: 0;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-family: var(--font-display);
  font-size: 1.3rem;
  font-weight: 800;
  color: #fff;
  background: var(--signal);
}

.user-meta {
  display: flex;
  flex-direction: column;
  min-width: 0;
  flex: 1;
}

.user-name {
  font-size: 0.88rem;
  font-weight: 600;
  color: var(--chalk);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.user-role {
  font-size: 0.76rem;
  color: var(--text-muted);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.btn-logout {
  width: 34px;
  height: 34px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  color: var(--text-muted);
  flex-shrink: 0;
  transition: color 0.2s ease, background 0.2s ease;
}

.btn-logout:hover {
  color: var(--danger);
  background: var(--danger-subtle);
}

/* ---------- MAIN ---------- */
.admin-main-wrap {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  background: var(--bg-color);
}

.admin-topbar {
  position: sticky;
  top: 0;
  z-index: 50;
  height: 68px;
  flex-shrink: 0;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  padding: var(--sat) 1.5rem 0;
  background: rgba(var(--ink-rgb), 0.92);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  border-bottom: 1px solid var(--surface-border);
}

.topbar-left {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  min-width: 0;
}

.mobile-menu-btn {
  display: none;
  width: 40px;
  height: 40px;
  justify-content: center;
  color: var(--chalk);
  box-shadow: inset 0 0 0 1px var(--ink-600);
}

.breadcrumb {
  display: flex;
  align-items: baseline;
  gap: 0.6rem;
  min-width: 0;
}

.bc-root {
  font-size: 0.85rem;
  color: var(--text-muted);
}

.bc-sep {
  color: var(--ink-500);
}

.bc-current {
  font-family: var(--font-display);
  font-size: 1.6rem;
  font-weight: 800;
  text-transform: uppercase;
  line-height: 1;
  color: var(--chalk);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.topbar-right {
  display: flex;
  align-items: center;
  gap: 0.6rem;
}

.health-pill {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  height: 34px;
  padding: 0 0.75rem;
  font-size: 0.8rem;
  font-weight: 600;
  color: var(--success);
  box-shadow: inset 0 0 0 1px rgba(43, 214, 123, 0.35);
}

.status-dot {
  width: 8px;
  height: 8px;
  background: var(--success);
  animation: pulse-dot 2s steps(1) infinite;
}

@keyframes pulse-dot {
  50% { opacity: 0.35; }
}

.admin-profile-pill {
  display: inline-flex;
  align-items: stretch;
  height: 34px;
}

.pill-name {
  display: inline-flex;
  align-items: center;
  padding: 0 0.75rem;
  font-size: 0.85rem;
  font-weight: 600;
  color: var(--ink-900);
  background: var(--chalk);
}

.pill-tag {
  display: inline-flex;
  align-items: center;
  padding: 0 0.85rem 0 0.6rem;
  font-size: 0.72rem;
  font-weight: 700;
  color: #fff;
  background: var(--signal);
  clip-path: polygon(0 0, 100% 0, calc(100% - 8px) 100%, 0 100%);
}

.admin-body {
  flex: 1;
  min-height: calc(100vh - 68px);
}

.custom-scroll::-webkit-scrollbar {
  width: 4px;
}

@media (max-width: 1024px) {
  .mobile-menu-btn {
    display: inline-flex;
    align-items: center;
  }

  .admin-sidebar {
    position: fixed;
    top: 0;
    left: 0;
    bottom: 0;
    transform: translateX(-100%);
    transition: transform 0.3s var(--ease-wipe);
    padding-top: var(--sat);
  }

  .admin-sidebar.mobile-open {
    transform: translateX(0);
    box-shadow: 20px 0 60px rgba(0, 0, 0, 0.5);
  }

  .sidebar-backdrop {
    position: fixed;
    inset: 0;
    background: rgba(var(--ink-rgb), 0.8);
    z-index: 85;
  }

  .btn-collapse {
    display: none;
  }

  .admin-topbar {
    padding: var(--sat) 1rem 0;
    height: 60px;
  }
}

@media (max-width: 640px) {
  .health-label,
  .pill-name,
  .bc-root,
  .bc-sep {
    display: none;
  }

  .health-pill {
    width: 34px;
    padding: 0;
    justify-content: center;
  }

  .bc-current {
    font-size: 1.35rem;
  }
}
</style>

<style>
/* Admin-wide polish for view headings (unscoped, scoped by layout class) */
.admin-shell .admin-body .page-title {
  font-family: var(--font-display);
  font-size: clamp(2rem, 3.2vw, 2.7rem);
  font-weight: 900;
  line-height: 0.95;
  text-transform: uppercase;
  letter-spacing: 0.005em;
  color: var(--chalk);
}

.admin-shell .admin-body .page-subtitle {
  font-size: 0.92rem;
  color: var(--text-secondary);
}
/* Shared admin primitives — one system across all views */
.admin-shell .admin-body .minimal-table th {
  font-size: 0.78rem;
  font-weight: 600;
  letter-spacing: 0;
  color: var(--text-muted);
  background: var(--ink-900);
}

.admin-shell .admin-body .minimal-table tbody tr:hover {
  background: var(--ink-800);
}

.admin-shell .admin-body .kpi-value,
.admin-shell .admin-body .stat-value,
.admin-shell .admin-body .metric-value,
.admin-shell .admin-body .stat-number,
.admin-shell .admin-body .big-num {
  font-family: var(--font-display);
  font-weight: 800;
  font-size: 2.6rem;
  line-height: 0.95;
  font-variant-numeric: tabular-nums;
}

.admin-shell .admin-body .form-input,
.admin-shell .admin-body .search-input,
.admin-shell .admin-body select,
.admin-shell .admin-body textarea {
  background-color: var(--ink-950);
  border-color: var(--ink-600);
  border-radius: 0;
  color: var(--chalk);
}

.admin-shell .admin-body .form-input:focus,
.admin-shell .admin-body .search-input:focus,
.admin-shell .admin-body select:focus,
.admin-shell .admin-body textarea:focus {
  border-color: var(--chalk-dim);
  box-shadow: inset 3px 0 0 var(--signal);
}

.admin-shell .admin-body .btn-primary,
.admin-shell .admin-body .btn-primary-action {
  border-radius: 0;
  clip-path: polygon(0 0, 100% 0, calc(100% - 8px) 100%, 0 100%);
  padding-right: 1.15rem;
}

.admin-shell .admin-body .panel,
.admin-shell .admin-body .kpi-card,
.admin-shell .admin-body .modal-card,
.admin-shell .admin-body .table-container {
  border-radius: 0;
}

.admin-shell .admin-body .kpi-card:hover {
  border-color: var(--surface-border-hover);
  box-shadow: inset 3px 0 0 var(--signal);
}

.admin-shell .admin-body .tab-pill.active {
  background: var(--chalk);
  color: var(--ink-900);
  border-color: var(--chalk);
}
</style>
