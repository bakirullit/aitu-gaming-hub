import { createRouter, createWebHistory } from 'vue-router'
import { authApi } from '../services/api'
import { isUserAdmin } from '../utils/auth'

import Home from '../views/Home.vue'
import About from '../views/About.vue'
import Admin from '../views/Admin.vue'
import Chats from '../views/Chats.vue'
import Disciplines from '../views/Disciplines.vue'
import Login from '../views/Login.vue'
import Tournaments from '../views/Tournaments.vue'
import Lootbox from '../views/Lootbox.vue'
import Dashboard from '../views/Dashboard.vue'
import AdminTournaments from '../views/AdminTournaments.vue'
import Helpdesk from '../views/Helpdesk.vue'
import Minecraft from '../views/Minecraft.vue'
import Broadcast from '../views/Broadcast.vue'
import AdminLootbox from '../views/AdminLootbox.vue'
import Logs from '../views/Logs.vue'
import Settings from '../views/Settings.vue'

import AdminLayout from '../layouts/AdminLayout.vue'

const routes = [
  { path: '/', component: Home },
  { path: '/about', component: About },
  { path: '/tournaments', component: Tournaments },
  { path: '/lootbox', component: Lootbox },
  { path: '/login', component: Login },

  // Admin Routes with Left Sidebar Layout
  {
    path: '/admin',
    component: AdminLayout,
    meta: { requiresAuth: true, requiresAdmin: true },
    children: [
      { path: '', component: Admin },
      { path: 'dashboard', component: Dashboard },
      { path: 'tournaments', component: AdminTournaments },
      { path: 'disciplines', component: Disciplines },
      { path: 'helpdesk', component: Helpdesk },
      { path: 'minecraft', component: Minecraft },
      { path: 'chats', component: Chats },
      { path: 'broadcast', component: Broadcast },
      { path: 'lootbox', component: AdminLootbox },
      { path: 'logs', component: Logs },
      { path: 'settings', component: Settings },
    ]
  },
]


const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach(async (to, from, next) => {
  let isAuthenticated = !!localStorage.getItem('access_token')

  // If not authenticated yet but inside Telegram Web App, try seamless authentication
  if (!isAuthenticated && window.Telegram?.WebApp?.initData) {
    try {
      const res = await authApi.loginTelegramWebApp(window.Telegram.WebApp.initData)
      if (res.data?.access_token) {
        const userObj = {
          ...(res.data.user || {}),
          is_admin: Boolean(res.data.is_admin ?? res.data.user?.is_admin),
        }
        localStorage.setItem('access_token', res.data.access_token)
        localStorage.setItem('user', JSON.stringify(userObj))
        window.dispatchEvent(new Event('auth-changed'))
        isAuthenticated = true
      }
    } catch (e) {
      console.warn('Seamless login in router guard failed:', e)
    }
  }

  const requiresAuth = to.matched.some(record => record.meta.requiresAuth)
  const requiresAdmin = to.matched.some(record => record.meta.requiresAdmin)
  const isAdmin = isAuthenticated && isUserAdmin()

  if (requiresAuth && !isAuthenticated) {
    next('/login')
  } else if (requiresAdmin && !isAdmin) {
    next('/')
  } else if (to.path === '/login' && isAuthenticated) {
    next(isAdmin ? '/admin' : '/')
  } else {
    next()
  }
})


export default router