<template>
  <div class="admin-container">
    <AdminNav />

    <!-- Toast Notification Banner -->
    <transition name="fade">
      <div v-if="toast.show" class="toast" :class="toast.type">
        <span>{{ toast.message }}</span>
        <button @click="toast.show = false" class="toast-close">✕</button>
      </div>
    </transition>

    <main class="page-body">
      <!-- Official System Chats Configuration Card -->
      <div class="system-chats-panel">
        <div class="panel-header">
          <div class="panel-header-left">
            <div class="panel-pill">Роли и назначение чатов</div>
            <h3>Официальные служебные чаты</h3>
            <p class="panel-desc">
              Выберите Telegram-чаты из выпадающего списка для каждого служебного направления. Бот должен быть предварительно добавлен в группу/супергруппу.
            </p>
          </div>
          <div class="panel-header-actions">
            <button 
              @click="saveSystemBindings" 
              :disabled="savingBindings" 
              class="btn-save-bindings"
            >
              <span v-if="savingBindings">💾 Сохранение...</span>
              <span v-else>💾 Сохранить назначения</span>
            </button>
          </div>
        </div>

        <div class="system-chats-grid">
          <!-- 1. smm-chat -->
          <div class="sys-chat-card">
            <div class="sys-card-top">
              <div class="sys-icon smm">📱</div>
              <div class="sys-meta">
                <span class="sys-code mono">smm-chat</span>
                <span class="sys-role-badge smm">SMM Отдел</span>
              </div>
            </div>
            <p class="sys-desc">Координация публикаций, подготовка постов и медиа-анонсов турниров</p>
            
            <div class="sys-select-wrap">
              <label class="sys-label">Назначенный чат:</label>
              <select v-model="systemBindings.smm_chat_id" class="sys-dropdown">
                <option :value="null">— Не назначен —</option>
                <option v-for="c in chats" :key="c.chat_id" :value="c.chat_id">
                  {{ c.title }} ({{ c.member_count || 0 }} уч.) [ID: {{ c.chat_id }}]
                </option>
              </select>
            </div>

            <div v-if="getBoundChatInfo(systemBindings.smm_chat_id)" class="sys-bound-info">
              <span class="status-pulse active"></span>
              <span class="sys-bound-title">{{ getBoundChatInfo(systemBindings.smm_chat_id).title }}</span>
              <span class="sys-bound-id mono">{{ systemBindings.smm_chat_id }}</span>
            </div>
            <div v-else class="sys-bound-info unassigned">
              <span class="status-pulse empty"></span>
              <span class="sys-bound-text">Чат не выбран</span>
            </div>
          </div>

          <!-- 2. managers-chat -->
          <div class="sys-chat-card">
            <div class="sys-card-top">
              <div class="sys-icon managers">💼</div>
              <div class="sys-meta">
                <span class="sys-code mono">managers-chat</span>
                <span class="sys-role-badge managers">Менеджеры</span>
              </div>
            </div>
            <p class="sys-desc">Чат турнирных менеджеров, обработка заявок команд и организация сеток</p>

            <div class="sys-select-wrap">
              <label class="sys-label">Назначенный чат:</label>
              <select v-model="systemBindings.managers_chat_id" class="sys-dropdown">
                <option :value="null">— Не назначен —</option>
                <option v-for="c in chats" :key="c.chat_id" :value="c.chat_id">
                  {{ c.title }} ({{ c.member_count || 0 }} уч.) [ID: {{ c.chat_id }}]
                </option>
              </select>
            </div>

            <div v-if="getBoundChatInfo(systemBindings.managers_chat_id)" class="sys-bound-info">
              <span class="status-pulse active"></span>
              <span class="sys-bound-title">{{ getBoundChatInfo(systemBindings.managers_chat_id).title }}</span>
              <span class="sys-bound-id mono">{{ systemBindings.managers_chat_id }}</span>
            </div>
            <div v-else class="sys-bound-info unassigned">
              <span class="status-pulse empty"></span>
              <span class="sys-bound-text">Чат не выбран</span>
            </div>
          </div>

          <!-- 3. staff-main-chat -->
          <div class="sys-chat-card">
            <div class="sys-card-top">
              <div class="sys-icon staff">👥</div>
              <div class="sys-meta">
                <span class="sys-code mono">staff-main-chat</span>
                <span class="sys-role-badge staff">Главный Staff</span>
              </div>
            </div>
            <p class="sys-desc">Единая генеральная беседа всего организационного состава и судей</p>

            <div class="sys-select-wrap">
              <label class="sys-label">Назначенный чат:</label>
              <select v-model="systemBindings.staff_main_chat_id" class="sys-dropdown">
                <option :value="null">— Не назначен —</option>
                <option v-for="c in chats" :key="c.chat_id" :value="c.chat_id">
                  {{ c.title }} ({{ c.member_count || 0 }} уч.) [ID: {{ c.chat_id }}]
                </option>
              </select>
            </div>

            <div v-if="getBoundChatInfo(systemBindings.staff_main_chat_id)" class="sys-bound-info">
              <span class="status-pulse active"></span>
              <span class="sys-bound-title">{{ getBoundChatInfo(systemBindings.staff_main_chat_id).title }}</span>
              <span class="sys-bound-id mono">{{ systemBindings.staff_main_chat_id }}</span>
            </div>
            <div v-else class="sys-bound-info unassigned">
              <span class="status-pulse empty"></span>
              <span class="sys-bound-text">Чат не выбран</span>
            </div>
          </div>

          <!-- 4. administration-chat -->
          <div class="sys-chat-card">
            <div class="sys-card-top">
              <div class="sys-icon admin">👑</div>
              <div class="sys-meta">
                <span class="sys-code mono">administration-chat</span>
                <span class="sys-role-badge admin">Администрация</span>
              </div>
            </div>
            <p class="sys-desc">Закрытый канал руководства: критические системные логи, безопасность и решения</p>

            <div class="sys-select-wrap">
              <label class="sys-label">Назначенный чат:</label>
              <select v-model="systemBindings.administration_chat_id" class="sys-dropdown">
                <option :value="null">— Не назначен —</option>
                <option v-for="c in chats" :key="c.chat_id" :value="c.chat_id">
                  {{ c.title }} ({{ c.member_count || 0 }} уч.) [ID: {{ c.chat_id }}]
                </option>
              </select>
            </div>

            <div v-if="getBoundChatInfo(systemBindings.administration_chat_id)" class="sys-bound-info">
              <span class="status-pulse active"></span>
              <span class="sys-bound-title">{{ getBoundChatInfo(systemBindings.administration_chat_id).title }}</span>
              <span class="sys-bound-id mono">{{ systemBindings.administration_chat_id }}</span>
            </div>
            <div v-else class="sys-bound-info unassigned">
              <span class="status-pulse empty"></span>
              <span class="sys-bound-text">Чат не выбран</span>
            </div>
          </div>
        </div>
      </div>

      <!-- Toolbar -->
      <div class="toolbar">
        <div class="toolbar-title">
          <h2>Все обнаруженные чаты бота</h2>
          <span class="count-badge">{{ filteredChats.length }} identified</span>
        </div>

        <div class="toolbar-controls">
          <div class="search-wrap">
            <input 
              v-model="searchQuery" 
              type="text" 
              placeholder="Search chat title, @username, or ID..." 
              class="search-input"
            />
          </div>

          <label class="filter-toggle">
            <input type="checkbox" v-model="activeOnly" @change="fetchChats" />
            <span>Active only</span>
          </label>

          <button @click="fetchChats" :disabled="loading" class="btn-subtle" title="Refresh list">
            <span :class="{ 'spin-icon': loading }">🔄</span> Refresh
          </button>
        </div>
      </div>

      <!-- Chats Table -->
      <div class="table-container">
        <table v-if="!loading || chats.length > 0" class="minimal-table">
          <thead>
            <tr>
              <th>Chat / Community</th>
              <th>Chat ID</th>
              <th>Type</th>
              <th>Members</th>
              <th>Permissions</th>
              <th>Status</th>
              <th class="text-right">Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="chat in filteredChats" :key="chat.chat_id">
              <td>
                <div class="chat-info-col">
                  <span class="chat-type-icon">{{ getChatIcon(chat.chat_type) }}</span>
                  <div class="chat-text">
                    <span class="chat-title">{{ chat.title }}</span>
                    <a 
                      v-if="chat.username" 
                      :href="'https://t.me/' + chat.username" 
                      target="_blank" 
                      rel="noopener" 
                      class="chat-username"
                    >
                      @{{ chat.username }} ↗
                    </a>
                  </div>
                </div>
              </td>
              <td>
                <div class="id-copy-wrap">
                  <code class="mono id-badge">{{ chat.chat_id }}</code>
                  <button 
                    @click="copyToClipboard(chat.chat_id, 'Chat ID copied!')" 
                    class="btn-copy" 
                    title="Copy Chat ID"
                  >
                    📋
                  </button>
                </div>
              </td>
              <td>
                <span class="pill-badge" :class="chat.chat_type">
                  {{ formatChatType(chat.chat_type) }}
                </span>
              </td>
              <td>
                <span class="member-count mono">
                  {{ chat.member_count != null ? chat.member_count.toLocaleString() : '—' }}
                </span>
              </td>
              <td>
                <span 
                  class="badge-permission" 
                  :class="chat.can_invite_users ? 'perm-yes' : 'perm-no'"
                >
                  {{ chat.can_invite_users ? '🔑 Invites Allowed' : '🔒 No Invite Rights' }}
                </span>
              </td>
              <td>
                <div class="status-dot-wrap">
                  <span class="status-dot" :class="chat.is_active ? 'active' : 'inactive'"></span>
                  <span class="status-text">{{ chat.is_active ? 'Active' : 'Bot Removed' }}</span>
                </div>
              </td>
              <td class="text-right">
                <div class="actions">
                  <button 
                    @click="syncChat(chat)" 
                    :disabled="syncingId === chat.chat_id" 
                    class="btn-subtle small" 
                    title="Sync metadata from Telegram"
                  >
                    {{ syncingId === chat.chat_id ? 'Syncing...' : '🔄 Sync' }}
                  </button>
                  <button 
                    @click="openInviteModal(chat)" 
                    :disabled="!chat.is_active || !chat.can_invite_users" 
                    class="btn-invite small" 
                    :title="chat.can_invite_users ? 'Create invite link' : 'Bot needs admin rights with invite users permission'"
                  >
                    🔗 Invite Link
                  </button>
                </div>
              </td>
            </tr>
            <tr v-if="filteredChats.length === 0 && !loading">
              <td colspan="7" class="empty-state">
                <div class="empty-wrap">
                  <p class="empty-title">No Telegram chats found</p>
                  <p class="empty-sub">
                    Add the bot to a Telegram group or channel and make it an admin to see it appear here automatically.
                  </p>
                </div>
              </td>
            </tr>
          </tbody>
        </table>

        <div v-if="loading" class="loading-overlay">
          <div class="minimal-spinner"></div>
        </div>
      </div>
    </main>

    <!-- Modal: Generate Invite Link -->
    <transition name="fade">
      <div v-if="showInviteModal" class="modal-overlay" @click.self="closeInviteModal">
        <div class="modal">
          <div class="modal-top">
            <h3 class="modal-heading">Create Invite Link</h3>
            <button @click="closeInviteModal" class="btn-close">✕</button>
          </div>

          <div class="modal-body">
            <p class="modal-chat-meta">
              Target: <b>{{ selectedChat?.title }}</b> (<code>{{ selectedChat?.chat_id }}</code>)
            </p>

            <form @submit.prevent="generateInviteLink">
              <div class="form-group">
                <label>Link Name (Optional)</label>
                <input 
                  v-model="inviteForm.name" 
                  type="text" 
                  maxlength="32" 
                  placeholder="e.g. CS2 Tournament Players" 
                  class="form-input"
                />
              </div>

              <div class="form-row">
                <div class="form-group">
                  <label>Expiration</label>
                  <select v-model="inviteForm.duration" class="form-input">
                    <option value="none">No expiration (Permanent)</option>
                    <option value="1h">1 Hour</option>
                    <option value="1d">1 Day (24 hours)</option>
                    <option value="7d">7 Days (1 week)</option>
                    <option value="30d">30 Days</option>
                  </select>
                </div>

                <div class="form-group">
                  <label>Member Limit (Optional)</label>
                  <input 
                    v-model.number="inviteForm.member_limit" 
                    type="number" 
                    min="1" 
                    max="99999" 
                    placeholder="Unlimited" 
                    class="form-input"
                  />
                </div>
              </div>

              <!-- Generated Link Display -->
              <div v-if="generatedLink" class="generated-link-box">
                <label class="generated-label">Generated Link:</label>
                <div class="link-copy-row">
                  <input 
                    :value="generatedLink" 
                    readonly 
                    class="form-input mono link-text" 
                  />
                  <button 
                    type="button" 
                    @click="copyToClipboard(generatedLink, 'Invite link copied!')" 
                    class="btn-primary-action"
                  >
                    Copy
                  </button>
                </div>
              </div>

              <div class="modal-actions">
                <button type="button" @click="closeInviteModal" class="btn-subtle">
                  {{ generatedLink ? 'Close' : 'Cancel' }}
                </button>
                <button 
                  type="submit" 
                  :disabled="generatingLink" 
                  class="btn-primary-action"
                >
                  {{ generatingLink ? 'Generating...' : (generatedLink ? 'Generate Another' : 'Generate Link') }}
                </button>
              </div>
            </form>
          </div>
        </div>
      </div>
    </transition>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { chatApi } from '../services/api'
import AdminNav from '../components/AdminNav.vue'

const router = useRouter()

const chats = ref([])
const loading = ref(false)
const searchQuery = ref('')
const activeOnly = ref(true)
const syncingId = ref(null)

const currentUser = ref(null)

const toast = ref({
  show: false,
  message: '',
  type: 'info',
})

const showToast = (message, type = 'info') => {
  toast.value = { show: true, message, type }
  setTimeout(() => {
    toast.value.show = false
  }, 4000)
}

const loadCurrentUser = () => {
  try {
    const raw = localStorage.getItem('user')
    if (raw) currentUser.value = JSON.parse(raw)
  } catch (e) {
    currentUser.value = null
  }
}

const logout = () => {
  localStorage.removeItem('access_token')
  localStorage.removeItem('user')
  router.push('/login')
}

// Fetch chats
const fetchChats = async () => {
  loading.value = true
  try {
    const res = await chatApi.getChats({ active_only: activeOnly.value })
    chats.value = res.data || []
  } catch (err) {
    showToast(err.response?.data?.detail || 'Failed to fetch chats', 'error')
  } finally {
    loading.value = false
  }
}

// Filtered chats list
const filteredChats = computed(() => {
  if (!searchQuery.value.trim()) return chats.value
  const q = searchQuery.value.toLowerCase().trim()
  return chats.value.filter(c => {
    const title = (c.title || '').toLowerCase()
    const username = (c.username || '').toLowerCase()
    const idStr = String(c.chat_id)
    return title.includes(q) || username.includes(q) || idStr.includes(q)
  })
})

// Sync chat
const syncChat = async (chat) => {
  syncingId.value = chat.chat_id
  try {
    const res = await chatApi.syncChat(chat.chat_id)
    const updated = res.data
    const idx = chats.value.findIndex(c => c.chat_id === chat.chat_id)
    if (idx !== -1) {
      chats.value[idx] = updated
    }
    showToast(`Chat '${updated.title}' metadata synchronized!`, 'success')
  } catch (err) {
    showToast(err.response?.data?.detail || 'Failed to sync chat', 'error')
  } finally {
    syncingId.value = null
  }
}

// Invite link modal state
const showInviteModal = ref(false)
const selectedChat = ref(null)
const generatingLink = ref(false)
const generatedLink = ref('')

const inviteForm = ref({
  name: '',
  duration: 'none',
  member_limit: null,
})

const openInviteModal = (chat) => {
  selectedChat.value = chat
  generatedLink.value = ''
  inviteForm.value = {
    name: '',
    duration: 'none',
    member_limit: null,
  }
  showInviteModal.value = true
}

const closeInviteModal = () => {
  showInviteModal.value = false
  selectedChat.value = null
  generatedLink.value = ''
}

const generateInviteLink = async () => {
  if (!selectedChat.value) return
  generatingLink.value = true

  let expireDate = null
  const nowSec = Math.floor(Date.now() / 1000)
  if (inviteForm.value.duration === '1h') expireDate = nowSec + 3600
  else if (inviteForm.value.duration === '1d') expireDate = nowSec + 86400
  else if (inviteForm.value.duration === '7d') expireDate = nowSec + 604800
  else if (inviteForm.value.duration === '30d') expireDate = nowSec + 2592000

  try {
    const payload = {
      name: inviteForm.value.name.trim() || null,
      expire_date: expireDate,
      member_limit: inviteForm.value.member_limit || null,
    }
    const res = await chatApi.createInviteLink(selectedChat.value.chat_id, payload)
    generatedLink.value = res.data.invite_link
    showToast('Invite link generated successfully!', 'success')
  } catch (err) {
    showToast(err.response?.data?.detail || 'Failed to create invite link', 'error')
  } finally {
    generatingLink.value = false
  }
}

const copyToClipboard = async (text, successMsg = 'Copied!') => {
  try {
    await navigator.clipboard.writeText(String(text))
    showToast(successMsg, 'success')
  } catch (err) {
    showToast('Failed to copy', 'error')
  }
}

const getChatIcon = (type) => {
  switch (type) {
    case 'channel': return '📢'
    case 'supergroup': return '👥'
    case 'group': return '💬'
    default: return '💬'
  }
}

const formatChatType = (type) => {
  switch (type) {
    case 'channel': return 'Channel'
    case 'supergroup': return 'Supergroup'
    case 'group': return 'Group'
    default: return type
  }
}

// System chats bindings
const systemBindings = ref({
  smm_chat_id: null,
  managers_chat_id: null,
  staff_main_chat_id: null,
  administration_chat_id: null,
})
const savingBindings = ref(false)

const getBoundChatInfo = (chatId) => {
  if (!chatId) return null
  return chats.value.find(c => c.chat_id === chatId)
}

const fetchSystemBindings = async () => {
  try {
    const res = await chatApi.getSystemChats()
    if (res.data) {
      systemBindings.value = {
        smm_chat_id: res.data.smm_chat_id || null,
        managers_chat_id: res.data.managers_chat_id || null,
        staff_main_chat_id: res.data.staff_main_chat_id || null,
        administration_chat_id: res.data.administration_chat_id || null,
      }
    }
  } catch (err) {
    console.warn('Could not load system chat bindings:', err)
  }
}

const saveSystemBindings = async () => {
  savingBindings.value = true
  try {
    await chatApi.updateSystemChats(systemBindings.value)
    showToast('Назначения служебных чатов успешно сохранены!', 'success')
  } catch (err) {
    showToast(err.response?.data?.detail || 'Ошибка сохранения служебных чатов', 'error')
  } finally {
    savingBindings.value = false
  }
}

onMounted(() => {
  loadCurrentUser()
  fetchChats()
  fetchSystemBindings()
})
</script>

<style scoped>
.admin-container {
  min-height: 100vh;
  background-color: var(--bg-color, var(--ink-900));
  color: var(--text-primary, var(--chalk));
  padding-bottom: 5rem;
}

/* =========================================================
   OFFICIAL SYSTEM CHATS PANEL
   ========================================================= */
.system-chats-panel {
  background: linear-gradient(180deg, rgba(18, 22, 34, 0.85) 0%, rgba(13, 16, 26, 0.95) 100%);
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: var(--radius-md);
  padding: 1.75rem;
  margin-bottom: 2.25rem;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.35);
}

.panel-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 1.5rem;
  margin-bottom: 1.5rem;
  flex-wrap: wrap;
}

.panel-pill {
  display: inline-block;
  font-size: 0.68rem;
  font-weight: 800;
  color: var(--signal);
  background: rgba(var(--signal-rgb), 0.12);
  border: 1px solid rgba(var(--signal-rgb), 0.25);
  padding: 0.2rem 0.6rem;
  border-radius: var(--radius-sm);
  margin-bottom: 0.4rem;
}

.panel-header h3 {
  font-size: 1.35rem;
  font-weight: 700;
  color: #ffffff;
  margin: 0 0 0.35rem 0;
}

.panel-desc {
  font-size: 0.88rem;
  color: var(--text-secondary);
  margin: 0;
  max-width: 720px;
  line-height: 1.45;
}

.btn-save-bindings {
  padding: 0.65rem 1.4rem;
  background: linear-gradient(135deg, var(--signal) 0%, var(--signal-hot) 100%);
  color: #ffffff;
  font-size: 0.88rem;
  font-weight: 600;
  border: none;
  border-radius: var(--radius-md);
  cursor: pointer;
  box-shadow: 0 4px 14px rgba(var(--signal-rgb), 0.35);
  transition: all 0.15s ease;
  white-space: nowrap;
}

.btn-save-bindings:hover:not(:disabled) {
  transform: none;
  box-shadow: 0 6px 20px rgba(var(--signal-rgb), 0.5);
  filter: brightness(1.1);
}

.btn-save-bindings:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.system-chats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 1.25rem;
}

.sys-chat-card {
  background: rgba(255, 255, 255, 0.025);
  border: 1px solid rgba(255, 255, 255, 0.06);
  border-radius: var(--radius-md);
  padding: 1.25rem;
  display: flex;
  flex-direction: column;
  transition: all 0.2s ease;
}

.sys-chat-card:hover {
  border-color: rgba(255, 255, 255, 0.12);
  background: rgba(255, 255, 255, 0.04);
}

.sys-card-top {
  display: flex;
  align-items: center;
  gap: 0.85rem;
  margin-bottom: 0.5rem;
}

.sys-icon {
  width: 38px;
  height: 38px;
  border-radius: var(--radius-lg);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.2rem;
  flex-shrink: 0;
}

.sys-icon.smm { background: rgba(90, 169, 255, 0.15); border: 1px solid rgba(90, 169, 255, 0.25); }
.sys-icon.managers { background: rgba(255, 176, 32, 0.15); border: 1px solid rgba(255, 176, 32, 0.25); }
.sys-icon.staff { background: rgba(var(--signal-rgb), 0.15); border: 1px solid rgba(var(--signal-rgb), 0.25); }
.sys-icon.admin { background: rgba(var(--signal-rgb), 0.15); border: 1px solid rgba(var(--signal-rgb), 0.25); }

.sys-meta {
  display: flex;
  flex-direction: column;
  gap: 0.15rem;
}

.sys-code {
  font-size: 0.95rem;
  font-weight: 700;
  color: #ffffff;
}

.sys-role-badge {
  font-size: 0.65rem;
  font-weight: 700;
  padding: 0.1rem 0.45rem;
  border-radius: var(--radius-sm);
  width: fit-content;
}

.sys-role-badge.smm { background: rgba(90, 169, 255, 0.2); color: var(--info); }
.sys-role-badge.managers { background: rgba(255, 176, 32, 0.2); color: var(--warning); }
.sys-role-badge.staff { background: rgba(var(--signal-rgb), 0.2); color: var(--signal); }
.sys-role-badge.admin { background: rgba(var(--signal-rgb), 0.2); color: var(--signal); }

.sys-desc {
  font-size: 0.78rem;
  color: var(--text-secondary);
  margin: 0.25rem 0 0.85rem 0;
  line-height: 1.35;
  min-height: 34px;
}

.sys-select-wrap {
  margin-bottom: 0.75rem;
}

.sys-label {
  display: block;
  font-size: 0.72rem;
  color: var(--text-muted);
  margin-bottom: 0.35rem;
  font-weight: 600;
}

.sys-dropdown {
  width: 100%;
  padding: 0.6rem 0.85rem;
  background: var(--ink-900);
  border: 1px solid rgba(255, 255, 255, 0.12);
  border-radius: var(--radius-md);
  color: #ffffff;
  font-size: 0.82rem;
  cursor: pointer;
  outline: none;
  transition: all 0.15s;
}

.sys-dropdown:focus {
  border-color: var(--signal);
  box-shadow: 0 0 0 2px rgba(var(--signal-rgb), 0.2);
}

.sys-dropdown option {
  background: var(--ink-850);
  color: #ffffff;
}

.sys-bound-info {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.45rem 0.65rem;
  background: rgba(43, 214, 123, 0.08);
  border: 1px solid rgba(43, 214, 123, 0.2);
  border-radius: var(--radius-md);
  font-size: 0.75rem;
}

.sys-bound-info.unassigned {
  background: rgba(100, 116, 139, 0.08);
  border-color: rgba(100, 116, 139, 0.2);
}

.status-pulse {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  flex-shrink: 0;
}

.status-pulse.active {
  background: var(--success);
  box-shadow: 0 0 6px var(--success);
}

.status-pulse.empty {
  background: var(--text-muted);
}

.sys-bound-title {
  color: var(--chalk);
  font-weight: 600;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  flex: 1;
}

.sys-bound-id {
  color: var(--text-muted);
  font-size: 0.7rem;
}

.sys-bound-text {
  color: var(--text-muted);
  font-style: italic;
}

/* Header */
.header {
  position: sticky;
  top: 0;
  z-index: 50;
  background: rgba(var(--ink-rgb), 0.85);

  border-bottom: 1px solid var(--surface-border, rgba(255, 255, 255, 0.07));
}

.header-inner {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0.85rem 1.5rem;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 2rem;
}

.logo {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  text-decoration: none;
  color: inherit;
}

.brand-logo {
  height: 28px;
  width: auto;
}

.logo-pill {
  font-size: 0.65rem;
  font-weight: 700;
  background: rgba(var(--signal-rgb), 0.2);
  color: var(--signal-hot);
  padding: 2px 6px;
  border-radius: var(--radius-sm);
}

.nav {
  display: flex;
  gap: 0.5rem;
}

.nav-item {
  color: var(--text-muted, var(--text-secondary));
  text-decoration: none;
  font-size: 0.875rem;
  padding: 0.4rem 0.75rem;
  border-radius: var(--radius-md);
  transition: all 0.2s;
}

.nav-item:hover, .nav-item.active {
  color: #fff;
  background: rgba(255, 255, 255, 0.06);
}

.header-right {
  display: flex;
  align-items: center;
  gap: 1rem;
}

.admin-user {
  font-size: 0.875rem;
  color: var(--text-muted, var(--text-secondary));
}

.btn-ghost {
  background: none;
  border: none;
  color: var(--text-muted, var(--text-secondary));
  font-size: 0.875rem;
  cursor: pointer;
  padding: 0.35rem 0.6rem;
  border-radius: var(--radius-md);
}

.btn-ghost:hover {
  background: rgba(255, 255, 255, 0.06);
}

.text-danger {
  color: var(--signal) !important;
}

/* Page Body */
.page-body {
  max-width: 1200px;
  margin: 0 auto;
  padding: 2rem 1.5rem;
}

/* Toolbar */
.toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 1.5rem;
  gap: 1rem;
  flex-wrap: wrap;
}

.toolbar-title {
  display: flex;
  align-items: center;
  gap: 0.75rem;
}

.toolbar-title h2 {
  font-size: 1.5rem;
  font-weight: 700;
  margin: 0;
}

.count-badge {
  font-size: 0.75rem;
  background: rgba(255, 255, 255, 0.07);
  padding: 2px 8px;
  border-radius: var(--radius-sm);
  color: var(--text-secondary);
}

.toolbar-controls {
  display: flex;
  align-items: center;
  gap: 1rem;
}

.search-wrap {
  min-width: 260px;
}

.search-input {
  width: 100%;
  background: rgba(255, 255, 255, 0.04);
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: var(--radius-md);
  padding: 0.45rem 0.85rem;
  color: #fff;
  font-size: 0.875rem;
}

.search-input:focus {
  outline: none;
  border-color: var(--signal);
}

.filter-toggle {
  display: flex;
  align-items: center;
  gap: 0.45rem;
  font-size: 0.85rem;
  color: var(--text-secondary);
  cursor: pointer;
  user-select: none;
}

/* Buttons */
.btn-subtle {
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  color: var(--chalk);
  padding: 0.45rem 0.85rem;
  border-radius: var(--radius-md);
  font-size: 0.85rem;
  cursor: pointer;
  transition: all 0.2s;
}

.btn-subtle:hover:not(:disabled) {
  background: rgba(255, 255, 255, 0.1);
}

.btn-subtle.small {
  padding: 0.3rem 0.6rem;
  font-size: 0.775rem;
}

.btn-invite {
  background: rgba(var(--signal-rgb), 0.15);
  border: 1px solid rgba(var(--signal-rgb), 0.35);
  color: var(--info);
  padding: 0.3rem 0.65rem;
  border-radius: var(--radius-md);
  font-size: 0.775rem;
  cursor: pointer;
  transition: all 0.2s;
}

.btn-invite:hover:not(:disabled) {
  background: rgba(var(--signal-rgb), 0.28);
  color: #fff;
}

.btn-invite:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.btn-primary-action {
  background: var(--signal);
  color: #fff;
  border: none;
  padding: 0.5rem 1.1rem;
  border-radius: var(--radius-md);
  font-size: 0.875rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s;
}

.btn-primary-action:hover:not(:disabled) {
  background: var(--signal-hot);
}

.spin-icon {
  display: inline-block;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

/* Table */
.table-container {
  background: rgba(15, 17, 23, 0.7);
  border: 1px solid rgba(255, 255, 255, 0.07);
  border-radius: var(--radius-md);
  overflow-x: auto;
  position: relative;
}

.minimal-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.875rem;
}

.minimal-table th {
  text-align: left;
  padding: 0.85rem 1.25rem;
  font-size: 0.75rem;
  font-weight: 600;
  color: var(--text-muted);
  border-bottom: 1px solid rgba(255, 255, 255, 0.06);
}

.minimal-table td {
  padding: 0.95rem 1.25rem;
  border-bottom: 1px solid rgba(255, 255, 255, 0.04);
  vertical-align: middle;
}

.minimal-table tr:hover td {
  background: rgba(255, 255, 255, 0.02);
}

.text-right {
  text-align: right;
}

/* Chat Columns */
.chat-info-col {
  display: flex;
  align-items: center;
  gap: 0.75rem;
}

.chat-type-icon {
  font-size: 1.2rem;
}

.chat-text {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.chat-title {
  font-weight: 600;
  color: var(--chalk);
}

.chat-username {
  font-size: 0.775rem;
  color: var(--signal);
  text-decoration: none;
}

.chat-username:hover {
  text-decoration: underline;
}

.id-copy-wrap {
  display: flex;
  align-items: center;
  gap: 0.4rem;
}

.id-badge {
  font-size: 0.8rem;
  background: rgba(255, 255, 255, 0.05);
  padding: 2px 6px;
  border-radius: var(--radius-sm);
  color: var(--text-secondary);
}

.btn-copy {
  background: none;
  border: none;
  cursor: pointer;
  font-size: 0.85rem;
  opacity: 0.6;
  padding: 2px;
  transition: opacity 0.2s;
}

.btn-copy:hover {
  opacity: 1;
}

/* Badges */
.pill-badge {
  font-size: 0.75rem;
  font-weight: 600;
  padding: 3px 8px;
  border-radius: var(--radius-sm);
  text-transform: capitalize;
}

.pill-badge.supergroup {
  background: rgba(90, 169, 255, 0.15);
  color: var(--info);
}

.pill-badge.channel {
  background: rgba(var(--signal-rgb), 0.15);
  color: var(--info);
}

.pill-badge.group {
  background: rgba(43, 214, 123, 0.15);
  color: var(--success);
}

.badge-permission {
  font-size: 0.75rem;
  font-weight: 500;
  padding: 3px 8px;
  border-radius: var(--radius-md);
}

.perm-yes {
  background: rgba(43, 214, 123, 0.12);
  color: var(--success);
  border: 1px solid rgba(43, 214, 123, 0.25);
}

.perm-no {
  background: rgba(255, 255, 255, 0.05);
  color: var(--text-secondary);
  border: 1px solid rgba(255, 255, 255, 0.08);
}

.status-dot-wrap {
  display: flex;
  align-items: center;
  gap: 6px;
}

.status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
}

.status-dot.active {
  background: var(--success);
  box-shadow: 0 0 8px rgba(43, 214, 123, 0.5);
}

.status-dot.inactive {
  background: var(--signal);
}

.status-text {
  font-size: 0.8rem;
  color: var(--chalk-dim);
}

.actions {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 0.5rem;
}

/* Modals */
.modal-overlay {
  position: fixed;
  inset: 0;
  z-index: 100;
  background: rgba(0, 0, 0, 0.75);

  display: flex;
  align-items: center;
  justify-content: center;
  padding: 1.5rem;
}

.modal {
  width: 100%;
  max-width: 480px;
  background: var(--ink-850);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: var(--radius-md);
  padding: 1.75rem;
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.6);
}

.modal-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 1.25rem;
}

.modal-heading {
  font-size: 1.25rem;
  font-weight: 700;
  margin: 0;
}

.btn-close {
  background: none;
  border: none;
  color: var(--text-secondary);
  font-size: 1.1rem;
  cursor: pointer;
}

.modal-chat-meta {
  font-size: 0.85rem;
  color: var(--text-secondary);
  margin-bottom: 1.25rem;
}

.form-group {
  margin-bottom: 1rem;
}

.form-group label {
  display: block;
  font-size: 0.775rem;
  font-weight: 600;
  color: var(--text-secondary);
  margin-bottom: 0.35rem;
}

.form-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 1rem;
}

.form-input {
  width: 100%;
  background: rgba(255, 255, 255, 0.04);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: var(--radius-md);
  padding: 0.55rem 0.85rem;
  color: #fff;
  font-size: 0.875rem;
  box-sizing: border-box;
}

.form-input:focus {
  outline: none;
  border-color: var(--signal);
}

.generated-link-box {
  background: rgba(var(--signal-rgb), 0.08);
  border: 1px solid rgba(var(--signal-rgb), 0.25);
  border-radius: var(--radius-md);
  padding: 0.85rem;
  margin-bottom: 1.25rem;
}

.generated-label {
  display: block;
  font-size: 0.75rem;
  font-weight: 600;
  color: var(--signal-hot);
  margin-bottom: 0.4rem;
}

.link-copy-row {
  display: flex;
  gap: 0.5rem;
}

.link-text {
  flex: 1;
  background: rgba(0, 0, 0, 0.4);
}

.modal-actions {
  display: flex;
  justify-content: flex-end;
  gap: 0.75rem;
  margin-top: 1.5rem;
}

/* Toast */
.toast {
  position: fixed;
  bottom: 2rem;
  right: 2rem;
  z-index: 200;
  padding: 0.85rem 1.25rem;
  border-radius: var(--radius-md);
  font-size: 0.875rem;
  display: flex;
  align-items: center;
  gap: 1rem;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.4);
}

.toast.success {
  background: #065f46;
  border: 1px solid var(--success);
  color: #ecfdf5;
}

.toast.error {
  background: #7f1d1d;
  border: 1px solid var(--signal);
  color: #fef2f2;
}

.toast.info {
  background: var(--ink-800);
  border: 1px solid var(--signal);
  color: var(--chalk);
}

.toast-close {
  background: none;
  border: none;
  color: inherit;
  cursor: pointer;
}

.empty-state {
  text-align: center;
  padding: 3rem 1.5rem;
}

.empty-title {
  font-size: 1.1rem;
  font-weight: 600;
  color: var(--chalk-dim);
  margin-bottom: 0.5rem;
}

.empty-sub {
  font-size: 0.85rem;
  color: var(--text-muted);
  max-width: 420px;
  margin: 0 auto;
}

.mono {
  font-family: var(--font-mono);
}

/* Mobile responsive rules */
@media (max-width: 768px) {
  .header-inner {
    padding: 0.65rem 1rem;
    padding-top: max(0.65rem, var(--sat));
    flex-wrap: wrap;
    gap: 0.5rem;
  }
  .header-left {
    width: 100%;
    flex-wrap: wrap;
    gap: 0.5rem;
  }
  .nav {
    display: flex;
    overflow-x: auto;
    width: 100%;
    padding-bottom: 0.35rem;
    -webkit-overflow-scrolling: touch;
    scrollbar-width: none;
  }
  .nav::-webkit-scrollbar {
    display: none;
  }
  .nav-item {
    padding: 0.4rem 0.65rem;
    font-size: 0.82rem;
    white-space: nowrap;
  }
  .page-body {
    padding: 1rem 0.85rem;
  }
  .toolbar {
    flex-direction: column;
    align-items: stretch;
    gap: 0.75rem;
  }
  .toolbar-actions {
    flex-direction: column;
    width: 100%;
    gap: 0.5rem;
  }
  .search-wrap {
    width: 100%;
  }
  .search-input {
    width: 100%;
  }
  .btn-sync-all {
    width: 100%;
    justify-content: center;
  }
  .table-container {
    -webkit-overflow-scrolling: touch;
    border-radius: var(--radius-md);
  }
  .minimal-table {
    min-width: 650px;
  }
  .modal-box {
    width: 95vw;
    max-width: 95vw;
    margin: 1rem auto;
    padding: 1.25rem;
  }
  .form-row {
    grid-template-columns: 1fr;
    gap: 0.75rem;
  }
}
</style>

