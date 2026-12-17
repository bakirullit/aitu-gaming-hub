<template>
  <div class="admin-page">
    <AdminNav />

    <!-- Toast Notification -->
    <transition name="fade">
      <div v-if="toast.message" class="toast-banner" :class="toast.type">
        <span>{{ toast.message }}</span>
        <button @click="toast.message = ''" class="toast-close">✕</button>
      </div>
    </transition>

    <main class="page-body">
      <div class="server-tabs" style="margin-bottom: 14px;">
        <button
          class="server-tab"
          :class="{ active: activeSection === 'servers' }"
          @click="activeSection = 'servers'"
        >
          <span class="tab-name">🎮 Серверы и вайтлист</span>
        </button>
        <button
          class="server-tab"
          :class="{ active: activeSection === 'configs' }"
          @click="activeSection = 'configs'; fetchChatConfigs()"
        >
          <span class="tab-name">⚙️ Конфиги и чаты</span>
        </button>
      </div>

      <div v-if="activeSection === 'configs'" class="minecraft-grid">
        <div class="panel">
          <div class="panel-header">
            <div class="header-title-wrap">
              <h3>💬 Привязка Telegram-чатов</h3>
            </div>
          </div>
          <form @submit.prevent="saveChatConfigs" class="modal-form" style="padding: 18px;">
            <div class="form-group">
              <label>Чат сервера (онлайн по /online, краши, перезагрузки)</label>
              <select v-model="chatConfigs.server_chat_id" class="form-input" style="margin-bottom: 8px;">
                <option :value="null">— Не выбран —</option>
                <option v-for="c in availableChats" :key="c.chat_id" :value="c.chat_id">
                  {{ c.title }} ({{ c.chat_id }})
                </option>
              </select>
              <input
                v-model.number="chatConfigs.server_chat_id"
                type="number"
                placeholder="-1001234567890"
                class="form-input"
              />
            </div>

            <div class="form-group">
              <label>Чат стафф-сервера (апрувы вайтлиста)</label>
              <select v-model="chatConfigs.staff_chat_id" class="form-input" style="margin-bottom: 8px;">
                <option :value="null">— Не выбран —</option>
                <option v-for="c in availableChats" :key="c.chat_id" :value="c.chat_id">
                  {{ c.title }} ({{ c.chat_id }})
                </option>
              </select>
              <input
                v-model.number="chatConfigs.staff_chat_id"
                type="number"
                placeholder="-1001234567890"
                class="form-input"
              />
            </div>

            <div class="modal-actions" style="justify-content: flex-start;">
              <button type="submit" :disabled="savingConfigs" class="btn-submit">
                {{ savingConfigs ? 'Сохранение...' : 'Сохранить конфиг' }}
              </button>
            </div>
          </form>
        </div>

        <div class="panel">
          <div class="panel-header">
            <div class="header-title-wrap">
              <h3>📢 Оповещения в чат сервера</h3>
            </div>
          </div>
          <div class="modal-form" style="padding: 18px;">
            <div class="form-group">
              <label>Плановая перезагрузка (через минут)</label>
              <div style="display: flex; gap: 10px;">
                <input v-model.number="notifyMinutes" type="number" min="1" max="120" class="form-input" style="max-width: 110px;" />
                <button type="button" class="btn-primary-mini" :disabled="sendingNotify" @click="sendServerAlert('restart')">
                  🔄 Плановая перезагрузка
                </button>
              </div>
            </div>

            <div class="form-group">
              <label>Аварийное оповещение</label>
              <button type="button" class="btn-primary-mini" style="background: var(--danger);" :disabled="sendingNotify" @click="sendServerAlert('crash')">
                🚨 Сообщить о краше сервера
              </button>
            </div>

            <div class="form-group">
              <label>Произвольное сообщение в чат сервера</label>
              <textarea v-model="notifyCustomMessage" rows="3" placeholder="Технические работы завершены, сервер снова онлайн!" class="form-input" />
              <button type="button" class="btn-submit" style="margin-top: 8px;" :disabled="sendingNotify" @click="sendServerAlert('custom')">
                📨 Отправить в чат сервера
              </button>
            </div>
          </div>
        </div>
      </div>

      <template v-if="activeSection === 'servers'">
      <!-- Server Selector Tabs (Isolated per Server) -->
      <div v-if="serversList.length" class="server-tabs">
        <button
          v-for="srv in serversList"
          :key="srv.server_id"
          class="server-tab"
          :class="{ active: selectedServerId === srv.server_id }"
          @click="selectServer(srv.server_id)"
        >
          <span class="tab-dot" :class="srv.online ? 'online' : 'offline'" />
          <span class="tab-name">{{ srv.name }}</span>
          <span class="tab-meta font-mono">{{ srv.players_online }}/{{ srv.max_players }} · WL {{ srv.whitelist_count ?? 0 }}</span>
        </button>
      </div>

      <!-- Top Metrics & Server Status Card -->
      <div class="server-status-card">
        <div class="status-main">
          <div class="server-icon">⛏️</div>
          <div class="server-info">
            <div class="server-title-row">
              <h2>{{ activeServer?.name || 'AITU Minecraft Network' }}</h2>
              <span class="status-indicator" :class="activeServer?.online ? 'online' : 'offline'">
                {{ activeServer?.online ? `🟢 Онлайн (TPS: ${activeServer?.tps ?? '20.0'})` : '⚪ Оффлайн' }}
              </span>
            </div>
            <p class="server-host">
              <code>{{ activeServer?.public_address || serverStatus?.server_host }}</code>
              · ID: <code>{{ selectedServerId }}</code>
              · Версия: <strong>{{ activeServer?.version || serverStatus?.server_version }}</strong>
            </p>
          </div>
        </div>

        <div class="status-stats">
          <div class="stat-box">
            <span class="stat-num">{{ activeServer?.players_online || 0 }} / {{ activeServer?.max_players || 50 }}</span>
            <span class="stat-lbl">Игроков онлайн</span>
          </div>
          <div class="stat-box">
            <span class="stat-num">{{ total }}</span>
            <span class="stat-lbl">В вайтлисте</span>
          </div>
          <div class="stat-box">
            <span class="stat-num">{{ activeServer?.mspt ?? '—' }}</span>
            <span class="stat-lbl">MSPT</span>
          </div>
        </div>
      </div>

      <!-- Two-Panel Grid: Whitelist on Left, Server Details on Right -->
      <div class="minecraft-grid">
        <!-- Left: Whitelist Table -->
        <div class="panel">
          <div class="panel-header">
            <div class="header-title-wrap">
              <h3>👥 Игровой вайтлист</h3>
              <span class="badge">{{ total }} игроков</span>
            </div>
            <div class="header-actions">
              <input 
                v-model="searchQuery" 
                @input="debounceSearch"
                type="text" 
                placeholder="Поиск ника / баркода..." 
                class="search-mini"
              />
              <button @click="showAddModal = true" class="btn-primary-mini">
                + Добавить ник
              </button>
            </div>
          </div>

          <div class="table-wrap">
            <table v-if="!loading || whitelist.length > 0" class="mini-table">
              <thead>
                <tr>
                  <th>Никнейм</th>
                  <th>Студент AITU</th>
                  <th>Группа</th>
                  <th class="text-right">Действия</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="w in whitelist" :key="w.id">
                  <td>
                    <span class="player-nick">{{ w.nickname }}</span>
                  </td>
                  <td>
                    <div class="student-col">
                      <span>{{ w.student_name || 'Не привязан' }}</span>
                      <span v-if="w.barcode" class="barcode-sub">{{ w.barcode }}</span>
                    </div>
                  </td>
                  <td>
                    <span class="group-tag">{{ w.academic_group || '—' }}</span>
                  </td>
                  <td class="text-right">
                    <button @click="deleteWhitelist(w)" class="btn-kick" title="Удалить из вайтлиста">
                      ✕ Исключить
                    </button>
                  </td>
                </tr>
                <tr v-if="whitelist.length === 0 && !loading">
                  <td colspan="4" class="empty-state">Игроков не найдено</td>
                </tr>
              </tbody>
            </table>

            <div v-if="loading" class="loading-overlay">
              <div class="spinner"></div>
            </div>
          </div>

          <div class="pagination">
            <span class="page-info">Всего: {{ total }}</span>
            <div class="page-controls">
              <button @click="prevPage" :disabled="offset === 0" class="btn-page">◀</button>
              <button @click="nextPage" :disabled="offset + limit >= total" class="btn-page">▶</button>
            </div>
          </div>
        </div>

        <!-- Right: Server Details & Management Panel -->
        <div class="panel server-details-panel">
          <div class="panel-header">
            <div class="header-title-wrap">
              <h3>🌐 Параметры сервера</h3>
              <span class="badge">Campus SMP</span>
            </div>
          </div>

          <div class="server-details-body">
            <div class="detail-block">
              <span class="detail-label">Адрес подключения (Java Edition)</span>
              <div class="copy-field">
                <code>{{ activeServer?.public_address || serverStatus?.server_host || 'mc.y-not-devs.com' }}</code>
                <button @click="copyIp" class="btn-copy">
                  {{ copied ? 'Скопировано ✓' : 'Копировать' }}
                </button>
              </div>
            </div>

            <div class="detail-grid">
              <div class="detail-item">
                <span class="detail-label">Версия сборки</span>
                <span class="detail-val">{{ activeServer?.version || serverStatus?.server_version || 'Paper 26.3' }}</span>
              </div>
              <div class="detail-item">
                <span class="detail-label">Игроков онлайн</span>
                <span class="detail-val">{{ activeServer?.players_online || 0 }} / {{ activeServer?.max_players || 50 }}</span>
              </div>
              <div class="detail-item">
                <span class="detail-label">Вайтлист ({{ selectedServerId }})</span>
                <span class="detail-val text-green">{{ total }} игроков</span>
              </div>
              <div class="detail-item">
                <span class="detail-label">Порт игры</span>
                <span class="detail-val text-blue">{{ activeServer?.game_port || 25565 }}</span>
              </div>
            </div>

            <div class="bot-sync-card">
              <div class="sync-icon">🤖</div>
              <div class="sync-text">
                <strong>Студенческий вайтлист</strong>
                <p>Студенты AITU привязывают игровые никнеймы напрямую через Telegram-бота <code>@aitu_gaming_bot</code> по команде <code>/minecraft</code>.</p>
              </div>
            </div>

            <div class="quick-admin-actions">
              <button @click="showAddModal = true" class="btn-primary-action">
                + Добавить ник вручную
              </button>
              <button @click="fetchWhitelist(); fetchStatus()" class="btn-secondary-action">
                🔄 Обновить список
              </button>
            </div>
          </div>
        </div>
      </div>

      <!-- Player Profile Visual Nickname Card -->
      <div class="panel" style="margin-top: 20px;">
        <div class="panel-header">
          <div class="header-title-wrap">
            <h3>Мой игровой профиль Minecraft</h3>
            <span class="badge font-mono" v-if="myProfile">UUID: {{ myProfile.uuid }}</span>
          </div>
        </div>
        <div style="padding: 16px; display: flex; flex-wrap: wrap; gap: 12px; align-items: flex-end;">
          <div class="form-group" style="flex: 1; min-width: 240px; margin: 0;">
            <label>Визуальный никнейм (3–16 символов: латиница, цифры, _)</label>
            <input
              v-model="myNicknameInput"
              maxlength="16"
              pattern="[a-zA-Z0-9_]{3,16}"
              placeholder="Steve_AITU"
              class="form-input"
            />
          </div>
          <button @click="saveMyNickname" :disabled="savingMyNick" class="btn-primary-action">
            {{ savingMyNick ? 'Сохранение...' : 'Сохранить никнейм' }}
          </button>
          <span style="font-size: 12px; color: var(--text-secondary); width: 100%;">
            Имя применится при следующем входе на сервер. Прогресс, инвентарь и права привязаны к вашему Telegram ID.
          </span>
        </div>
      </div>

      <!-- Admin Player Access & Ban Management -->
      <div class="panel" style="margin-top: 20px;">
        <div class="panel-header">
          <div class="header-title-wrap">
            <h3>Управление доступом игроков</h3>
            <span class="badge">{{ playersTotal }} игроков</span>
          </div>
          <div class="header-actions">
            <input
              v-model="playersQuery"
              @input="debouncePlayersSearch"
              type="text"
              placeholder="Поиск: telegram_id, @username, ник..."
              class="search-mini"
            />
            <button @click="fetchPlayers" class="btn-secondary-action">Обновить</button>
          </div>
        </div>
        <div class="table-wrap">
          <table class="mini-table">
            <thead>
              <tr>
                <th>Telegram ID / @username</th>
                <th>MC Ник & UUID</th>
                <th>Вайтлист</th>
                <th>Бан</th>
                <th class="text-right">Действия</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="p in players" :key="p.telegram_id">
                <td>
                  <div class="student-col">
                    <span class="font-mono">{{ p.telegram_id }}</span>
                    <span class="barcode-sub">@{{ p.username || '—' }}</span>
                  </div>
                </td>
                <td>
                  <div class="student-col">
                    <span class="player-nick">
                      {{ p.mc_nickname || '—' }}
                      <span v-if="p.is_online" style="color: var(--success); font-size: 11px; margin-left: 6px;">● В игре</span>
                    </span>
                    <span class="barcode-sub font-mono" style="font-size: 11px;">{{ p.uuid }}</span>
                  </div>
                </td>
                <td>
                  <span class="group-tag">{{ p.is_whitelisted ? 'Активен' : 'Нет' }}</span>
                </td>
                <td>
                  <div v-if="p.is_banned" class="student-col">
                    <span style="color: var(--danger); font-weight: 600;">Забанен</span>
                    <span class="barcode-sub">{{ p.ban_reason || '—' }}</span>
                  </div>
                  <span v-else class="barcode-sub">Нет</span>
                </td>
                <td class="text-right">
                  <div class="action-cell-btns" style="display: flex; gap: 6px; justify-content: flex-end;">
                    <button @click="togglePlayerWhitelist(p)" class="btn-page">
                      {{ p.is_whitelisted ? 'Снять WL' : 'Выдать WL' }}
                    </button>
                    <button v-if="!p.is_banned" @click="openBanModal(p)" class="btn-kick">Бан</button>
                    <button v-else @click="unbanPlayerAction(p)" class="btn-page">Разбан</button>
                  </div>
                </td>
              </tr>
              <tr v-if="players.length === 0">
                <td colspan="5" class="empty-state">Игроки не найдены</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
      </template>
    </main>

    <!-- Ban Player Modal -->
    <div v-if="banModalPlayer" class="modal-backdrop" @click.self="banModalPlayer = null">
      <div class="modal-card">
        <div class="modal-header">
          <h3>Бан игрока {{ banModalPlayer.telegram_id }}</h3>
          <button @click="banModalPlayer = null" class="btn-close">✕</button>
        </div>
        <form @submit.prevent="submitBan" class="modal-form">
          <div class="form-group">
            <label>Причина</label>
            <input v-model="banForm.reason" placeholder="Нарушение правил сервера" class="form-input" />
          </div>
          <div class="form-group">
            <label>Срок в минутах (оставьте пустым для перманентного бана)</label>
            <input v-model.number="banForm.duration_minutes" type="number" min="1" placeholder="Например: 60" class="form-input" />
          </div>
          <div class="modal-actions">
            <button type="button" @click="banModalPlayer = null" class="btn-cancel">Отмена</button>
            <button type="submit" class="btn-submit">Забанить</button>
          </div>
        </form>
      </div>
    </div>

    <!-- Add Whitelist Modal -->
    <div v-if="showAddModal" class="modal-backdrop" @click.self="showAddModal = false">
      <div class="modal-card">
        <div class="modal-header">
          <h3>Добавить игрока в вайтлист</h3>
          <button @click="showAddModal = false" class="btn-close">✕</button>
        </div>
        <form @submit.prevent="addWhitelist" class="modal-form">
          <div class="form-group">
            <label>Игровой ник Minecraft (Java / Create) *</label>
            <input v-model="addForm.nickname" required placeholder="Notch" class="form-input" />
          </div>
          <div class="form-group">
            <label>Баркод студента AITU (опционально, 6 цифр)</label>
            <input v-model="addForm.barcode" placeholder="230101" class="form-input" />
          </div>
          <div class="modal-actions">
            <button type="button" @click="showAddModal = false" class="btn-cancel">Отмена</button>
            <button type="submit" :disabled="adding" class="btn-submit">
              {{ adding ? 'Добавление...' : 'Добавить в вайтлист' }}
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, nextTick } from 'vue'
import AdminNav from '../components/AdminNav.vue'
import { chatApi, minecraftAdminApi, minecraftProfileApi } from '../services/api'

const activeSection = ref('servers')
const availableChats = ref([])
const chatConfigs = ref({ server_chat_id: null, staff_chat_id: null })
const savingConfigs = ref(false)
const sendingNotify = ref(false)
const notifyMinutes = ref(5)
const notifyCustomMessage = ref('')

const fetchChatConfigs = async () => {
  try {
    const [cfgRes, chatsRes] = await Promise.all([
      minecraftAdminApi.getConfigs(),
      chatApi.getChats({ active_only: true }).catch(() => ({ data: [] })),
    ])
    chatConfigs.value = {
      server_chat_id: cfgRes.data?.server_chat_id ?? null,
      staff_chat_id: cfgRes.data?.staff_chat_id ?? null,
    }
    availableChats.value = chatsRes.data || []
  } catch (err) {
    console.warn('Could not fetch MC configs:', err)
  }
}

const saveChatConfigs = async () => {
  savingConfigs.value = true
  try {
    const payload = {
      server_chat_id: chatConfigs.value.server_chat_id ? Number(chatConfigs.value.server_chat_id) : null,
      staff_chat_id: chatConfigs.value.staff_chat_id ? Number(chatConfigs.value.staff_chat_id) : null,
    }
    const res = await minecraftAdminApi.updateConfigs(payload)
    chatConfigs.value = res.data
    showToast('Конфиги чатов сохранены', 'success')
  } catch (err) {
    showToast(err.response?.data?.detail || 'Ошибка сохранения конфига', 'error')
  } finally {
    savingConfigs.value = false
  }
}

const sendServerAlert = async (eventType) => {
  sendingNotify.value = true
  try {
    await minecraftAdminApi.sendNotification({
      event_type: eventType,
      server_id: selectedServerId.value || undefined,
      minutes: eventType === 'restart' ? Number(notifyMinutes.value || 5) : undefined,
      message: eventType === 'custom' ? notifyCustomMessage.value : undefined,
    })
    if (eventType === 'custom') notifyCustomMessage.value = ''
    showToast('Уведомление отправлено в чат сервера', 'success')
  } catch (err) {
    showToast(err.response?.data?.detail || 'Не удалось отправить уведомление', 'error')
  } finally {
    sendingNotify.value = false
  }
}

const loading = ref(false)
const serverStatus = ref(null)
const selectedServerId = ref('northgrid-vanilla')
const whitelist = ref([])
const total = ref(0)
const limit = ref(25)
const offset = ref(0)
const searchQuery = ref('')

const serversList = computed(() => serverStatus.value?.servers || [])
const activeServer = computed(
  () => serversList.value.find((s) => s.server_id === selectedServerId.value) || serversList.value[0] || null
)

const selectServer = (serverId) => {
  if (selectedServerId.value === serverId) return
  selectedServerId.value = serverId
  offset.value = 0
  fetchWhitelist()
  fetchPlayers()
}

const showAddModal = ref(false)
const adding = ref(false)
const addForm = ref({ nickname: '', barcode: '' })

const copied = ref(false)

const toast = ref({ message: '', type: 'info' })
const showToast = (message, type = 'info') => {
  toast.value = { message, type }
  setTimeout(() => { toast.value.message = '' }, 3500)
}

let searchTimeout = null

const fetchStatus = async () => {
  try {
    const res = await minecraftAdminApi.getStatus()
    serverStatus.value = res.data
    const list = res.data?.servers || []
    if (list.length && !list.some((s) => s.server_id === selectedServerId.value)) {
      selectedServerId.value = list[0].server_id
    }
  } catch (err) {
    console.warn('Could not fetch server status:', err)
  }
}

const fetchWhitelist = async () => {
  loading.value = true
  try {
    const res = await minecraftAdminApi.getWhitelist({
      server_id: selectedServerId.value || undefined,
      query: searchQuery.value || undefined,
      limit: limit.value,
      offset: offset.value,
    })
    whitelist.value = res.data.items || []
    total.value = res.data.total || 0
  } catch (err) {
    showToast('Ошибка загрузки вайтлиста', 'error')
  } finally {
    loading.value = false
  }
}

const debounceSearch = () => {
  clearTimeout(searchTimeout)
  searchTimeout = setTimeout(() => {
    offset.value = 0
    fetchWhitelist()
  }, 300)
}

const prevPage = () => {
  if (offset.value >= limit.value) {
    offset.value -= limit.value
    fetchWhitelist()
  }
}

const nextPage = () => {
  if (offset.value + limit.value < total.value) {
    offset.value += limit.value
    fetchWhitelist()
  }
}

const addWhitelist = async () => {
  adding.value = true
  try {
    await minecraftAdminApi.addWhitelist({
      ...addForm.value,
      server_id: selectedServerId.value,
    })
    showToast(`Ник «${addForm.value.nickname}» добавлен в вайтлист (${selectedServerId.value})!`, 'success')
    showAddModal.value = false
    addForm.value = { nickname: '', barcode: '' }
    fetchWhitelist()
    fetchStatus()
  } catch (err) {
    showToast(err.response?.data?.detail || 'Ошибка добавления в вайтлист', 'error')
  } finally {
    adding.value = false
  }
}

const deleteWhitelist = async (w) => {
  if (!confirm(`Удалить игрока «${w.nickname}» из вайтлиста (${selectedServerId.value})?`)) return
  try {
    await minecraftAdminApi.removeWhitelist(w.id, selectedServerId.value)
    showToast(`Игрок «${w.nickname}» исключен из вайтлиста`, 'info')
    fetchWhitelist()
    fetchStatus()
  } catch (err) {
    showToast(err.response?.data?.detail || 'Ошибка удаления из вайтлиста', 'error')
  }
}

const copyIp = async () => {
  const ip = activeServer.value?.public_address || serverStatus.value?.server_host || 'mc.y-not-devs.com'
  try {
    await navigator.clipboard.writeText(ip)
    copied.value = true
    setTimeout(() => { copied.value = false }, 2000)
    showToast('IP адрес сервера скопирован!', 'info')
  } catch (err) {
    showToast('Не удалось скопировать IP', 'error')
  }
}

const myProfile = ref(null)
const myNicknameInput = ref('')
const savingMyNick = ref(false)

const players = ref([])
const playersTotal = ref(0)
const playersQuery = ref('')
let playersSearchTimeout = null

const banModalPlayer = ref(null)
const banForm = ref({ reason: '', duration_minutes: null })

const fetchMyProfile = async () => {
  try {
    const res = await minecraftProfileApi.getProfile()
    myProfile.value = res.data
    myNicknameInput.value = res.data.mc_nickname || ''
  } catch (err) {
    console.warn('Could not fetch MC profile:', err)
  }
}

const saveMyNickname = async () => {
  const nick = myNicknameInput.value.trim()
  if (!/^[a-zA-Z0-9_]{3,16}$/.test(nick)) {
    showToast('Никнейм должен содержать 3–16 символов (латиница, цифры, _)', 'error')
    return
  }
  savingMyNick.value = true
  try {
    const res = await minecraftProfileApi.updateNickname(nick)
    showToast(res.data.message || 'Никнейм сохранён', 'success')
    await fetchMyProfile()
    fetchWhitelist()
    fetchPlayers()
  } catch (err) {
    showToast(err.response?.data?.detail || 'Ошибка сохранения никнейма', 'error')
  } finally {
    savingMyNick.value = false
  }
}

const fetchPlayers = async () => {
  try {
    const res = await minecraftAdminApi.getPlayers({
      server_id: selectedServerId.value || undefined,
      query: playersQuery.value || undefined,
      limit: 50,
      offset: 0,
    })
    players.value = res.data.items || []
    playersTotal.value = res.data.total || 0
  } catch (err) {
    console.warn('Could not fetch MC players:', err)
  }
}

const debouncePlayersSearch = () => {
  clearTimeout(playersSearchTimeout)
  playersSearchTimeout = setTimeout(() => {
    fetchPlayers()
  }, 300)
}

const togglePlayerWhitelist = async (p) => {
  try {
    await minecraftAdminApi.setWhitelist(p.telegram_id, !p.is_whitelisted, selectedServerId.value)
    showToast(
      p.is_whitelisted
        ? `Вайтлист снят (${selectedServerId.value})`
        : `Вайтлист выдан (${selectedServerId.value})`,
      'info'
    )
    fetchPlayers()
    fetchWhitelist()
    fetchStatus()
  } catch (err) {
    showToast(err.response?.data?.detail || 'Ошибка обновления вайтлиста', 'error')
  }
}

const openBanModal = (p) => {
  banModalPlayer.value = p
  banForm.value = { reason: '', duration_minutes: null }
}

const submitBan = async () => {
  if (!banModalPlayer.value) return
  try {
    await minecraftAdminApi.banPlayer(banModalPlayer.value.telegram_id, {
      reason: banForm.value.reason || undefined,
      duration_minutes: banForm.value.duration_minutes || undefined,
    })
    showToast(`Игрок ${banModalPlayer.value.telegram_id} забанен`, 'info')
    banModalPlayer.value = null
    fetchPlayers()
  } catch (err) {
    showToast(err.response?.data?.detail || 'Ошибка бана', 'error')
  }
}

const unbanPlayerAction = async (p) => {
  try {
    await minecraftAdminApi.unbanPlayer(p.telegram_id)
    showToast(`Бан снят с ${p.telegram_id}`, 'success')
    fetchPlayers()
  } catch (err) {
    showToast(err.response?.data?.detail || 'Ошибка разбана', 'error')
  }
}

onMounted(() => {
  fetchStatus()
  fetchWhitelist()
  fetchMyProfile()
  fetchPlayers()
})
</script>

<style scoped>
.admin-page {
  min-height: 100vh;
  background-color: var(--ink-900);
  color: var(--chalk);
  padding-bottom: 4rem;
}

.page-body {
  max-width: 1500px;
  margin: 0 auto;
  padding: 1.5rem;
}

.server-status-card {
  background: var(--ink-850);
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: var(--radius-md);
  padding: 1.25rem 1.5rem;
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 1.5rem;
  gap: 1.5rem;
  flex-wrap: wrap;
}

.status-main {
  display: flex;
  align-items: center;
  gap: 1rem;
}

.server-icon {
  font-size: 2rem;
  background: rgba(43, 214, 123, 0.1);
  width: 56px;
  height: 56px;
  border-radius: var(--radius-md);
  display: flex;
  align-items: center;
  justify-content: center;
}

.server-info h2 {
  margin: 0;
  font-size: 1.15rem;
  color: var(--chalk);
}

.server-title-row {
  display: flex;
  align-items: center;
  gap: 0.75rem;
}

.status-indicator {
  font-size: 0.72rem;
  font-weight: 600;
  padding: 0.15rem 0.5rem;
  border-radius: var(--radius-sm);
}

.status-indicator.online {
  background: rgba(43, 214, 123, 0.15);
  color: var(--success);
}

.status-indicator.offline {
  background: rgba(var(--signal-rgb), 0.15);
  color: var(--signal);
}

.server-host {
  margin: 0.25rem 0 0;
  font-size: 0.8rem;
  color: var(--text-secondary);
}

.server-host code {
  color: var(--success);
}

.status-stats {
  display: flex;
  gap: 1.5rem;
}

.stat-box {
  display: flex;
  flex-direction: column;
  text-align: right;
}

.stat-num {
  font-size: 1.35rem;
  font-weight: 700;
  color: #ffffff;
}

.stat-lbl {
  font-size: 0.72rem;
  color: var(--text-muted);
}

.minecraft-grid {
  display: grid;
  grid-template-columns: 1.1fr 1fr;
  gap: 1.5rem;
}

@media (max-width: 1024px) {
  .minecraft-grid {
    grid-template-columns: 1fr;
  }
}

.panel {
  background: var(--ink-850);
  border: 1px solid rgba(255, 255, 255, 0.07);
  border-radius: var(--radius-lg);
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

.panel-header {
  padding: 0.85rem 1.25rem;
  border-bottom: 1px solid rgba(255, 255, 255, 0.06);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.75rem;
  flex-wrap: wrap;
}

.header-title-wrap {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.header-title-wrap h3 {
  margin: 0;
  font-size: 0.95rem;
  color: var(--chalk);
}

.badge {
  font-size: 0.72rem;
  background: rgba(255, 255, 255, 0.08);
  padding: 0.1rem 0.45rem;
  border-radius: var(--radius-sm);
  color: var(--text-secondary);
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.search-mini {
  background: var(--ink-900);
  border: 1px solid rgba(255, 255, 255, 0.1);
  color: var(--chalk);
  font-size: 0.78rem;
  padding: 0.35rem 0.65rem;
  border-radius: var(--radius-md);
  width: 170px;
}

.btn-primary-mini {
  background: var(--success);
  border: none;
  color: #ffffff;
  font-weight: 600;
  font-size: 0.78rem;
  padding: 0.4rem 0.8rem;
  border-radius: var(--radius-md);
  cursor: pointer;
}

.table-wrap {
  position: relative;
  min-height: 250px;
  flex: 1;
}

.mini-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.82rem;
}

.mini-table th {
  background: rgba(255, 255, 255, 0.02);
  color: var(--text-muted);
  font-size: 0.7rem;
  padding: 0.65rem 1rem;
  border-bottom: 1px solid rgba(255, 255, 255, 0.05);
  text-align: left;
}

.mini-table td {
  padding: 0.65rem 1rem;
  border-bottom: 1px solid rgba(255, 255, 255, 0.03);
  vertical-align: middle;
}

.player-nick {
  font-weight: 700;
  color: var(--success);
  font-family: var(--font-mono);
}

.student-col {
  display: flex;
  flex-direction: column;
}

.barcode-sub {
  font-size: 0.7rem;
  color: var(--text-muted);
  font-family: var(--font-mono);
}

.group-tag {
  font-size: 0.72rem;
  color: var(--text-secondary);
  background: rgba(255, 255, 255, 0.04);
  padding: 0.1rem 0.35rem;
  border-radius: var(--radius-sm);
}

.btn-kick {
  background: transparent;
  border: 1px solid rgba(var(--signal-rgb), 0.3);
  color: var(--signal);
  font-size: 0.72rem;
  padding: 0.25rem 0.5rem;
  border-radius: var(--radius-sm);
  cursor: pointer;
}

.btn-kick:hover {
  background: rgba(var(--signal-rgb), 0.15);
}

.server-details-body {
  padding: 1.25rem;
  display: flex;
  flex-direction: column;
  gap: 1.25rem;
}

.detail-block {
  display: flex;
  flex-direction: column;
  gap: 0.4rem;
}

.detail-label {
  font-size: 0.72rem;
  color: var(--text-muted);
  font-weight: 600;
}

.copy-field {
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: var(--ink-950);
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: var(--radius-md);
  padding: 0.5rem 0.85rem;
  font-family: var(--font-mono);
  font-size: 0.85rem;
  color: var(--info);
}

.btn-copy {
  background: rgba(90, 169, 255, 0.1);
  border: 1px solid rgba(90, 169, 255, 0.3);
  color: var(--info);
  font-size: 0.72rem;
  padding: 0.25rem 0.6rem;
  border-radius: var(--radius-sm);
  cursor: pointer;
  transition: all 0.2s ease;
}

.btn-copy:hover {
  background: rgba(90, 169, 255, 0.25);
}

.detail-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 0.85rem;
  background: rgba(255, 255, 255, 0.02);
  border: 1px solid rgba(255, 255, 255, 0.05);
  border-radius: var(--radius-md);
  padding: 0.85rem 1rem;
}

.detail-item {
  display: flex;
  flex-direction: column;
  gap: 0.2rem;
}

.detail-val {
  font-size: 0.95rem;
  font-weight: 600;
  color: var(--chalk);
}

.detail-val.text-green {
  color: var(--success);
}

.detail-val.text-blue {
  color: var(--info);
}

.bot-sync-card {
  display: flex;
  gap: 0.85rem;
  align-items: flex-start;
  background: rgba(43, 214, 123, 0.05);
  border: 1px solid rgba(43, 214, 123, 0.15);
  border-radius: var(--radius-md);
  padding: 0.85rem 1rem;
}

.sync-icon {
  font-size: 1.5rem;
  line-height: 1;
}

.sync-text strong {
  display: block;
  font-size: 0.82rem;
  color: var(--success);
  margin-bottom: 0.25rem;
}

.sync-text p {
  margin: 0;
  font-size: 0.76rem;
  color: var(--text-secondary);
  line-height: 1.4;
}

.sync-text code {
  color: var(--info);
  background: rgba(0, 0, 0, 0.3);
  padding: 0.1rem 0.3rem;
  border-radius: var(--radius-sm);
}

.quick-admin-actions {
  display: flex;
  gap: 0.75rem;
  margin-top: 0.5rem;
}

.btn-primary-action {
  flex: 1;
  background: var(--success);
  border: none;
  color: #ffffff;
  font-weight: 600;
  font-size: 0.8rem;
  padding: 0.6rem 1rem;
  border-radius: var(--radius-md);
  cursor: pointer;
  transition: all 0.2s ease;
}

.btn-primary-action:hover {
  background: var(--success);
}

.btn-secondary-action {
  background: rgba(255, 255, 255, 0.06);
  border: 1px solid rgba(255, 255, 255, 0.12);
  color: var(--chalk);
  font-size: 0.8rem;
  padding: 0.6rem 0.85rem;
  border-radius: var(--radius-md);
  cursor: pointer;
  transition: all 0.2s ease;
}

.btn-secondary-action:hover {
  background: rgba(255, 255, 255, 0.1);
}

/* Modals */
.modal-backdrop {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.75);

  z-index: 200;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 1rem;
}

.modal-card {
  background: var(--ink-850);
  border: 1px solid rgba(255, 255, 255, 0.12);
  border-radius: var(--radius-md);
  width: 100%;
  max-width: 460px;
  overflow: hidden;
}

.modal-header {
  padding: 1rem 1.25rem;
  border-bottom: 1px solid rgba(255, 255, 255, 0.06);
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.modal-header h3 {
  margin: 0;
  font-size: 1rem;
  color: var(--chalk);
}

.modal-form {
  padding: 1.25rem;
}

.form-group {
  margin-bottom: 1rem;
}

.form-group label {
  display: block;
  font-size: 0.76rem;
  color: var(--text-secondary);
  margin-bottom: 0.35rem;
  font-weight: 500;
}

.form-input {
  width: 100%;
  background: var(--ink-900);
  border: 1px solid rgba(255, 255, 255, 0.1);
  color: #ffffff;
  padding: 0.5rem 0.75rem;
  border-radius: var(--radius-md);
  font-size: 0.85rem;
  box-sizing: border-box;
}

.modal-actions {
  display: flex;
  justify-content: flex-end;
  gap: 0.65rem;
  margin-top: 1.25rem;
}

.btn-cancel {
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  color: var(--text-secondary);
  padding: 0.45rem 0.85rem;
  border-radius: var(--radius-md);
  cursor: pointer;
}

.btn-submit {
  background: var(--success);
  border: none;
  color: #ffffff;
  font-weight: 600;
  padding: 0.45rem 1rem;
  border-radius: var(--radius-md);
  cursor: pointer;
}

.pagination {
  padding: 0.65rem 1rem;
  display: flex;
  align-items: center;
  justify-content: space-between;
  border-top: 1px solid rgba(255, 255, 255, 0.06);
  font-size: 0.78rem;
  color: var(--text-muted);
}

.page-controls {
  display: flex;
  gap: 0.4rem;
}

.btn-page {
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.08);
  color: var(--chalk-dim);
  font-size: 0.72rem;
  padding: 0.25rem 0.55rem;
  border-radius: var(--radius-sm);
  cursor: pointer;
}

.server-tabs {
  display: flex;
  flex-wrap: wrap;
  gap: 0.65rem;
  margin-bottom: 1rem;
}

.server-tab {
  display: flex;
  align-items: center;
  gap: 0.55rem;
  padding: 0.55rem 0.9rem;
  border-radius: var(--radius-md);
  border: 1px solid rgba(255, 255, 255, 0.08);
  background: rgba(15, 17, 26, 0.75);
  color: var(--text-secondary);
  font-size: 0.85rem;
  cursor: pointer;
  transition: all 0.15s ease;
}

.server-tab:hover {
  border-color: rgba(255, 255, 255, 0.2);
  color: var(--chalk);
}

.server-tab.active {
  background: rgba(255, 107, 0, 0.12);
  border-color: var(--signal);
  color: #ffffff;
}

.tab-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
}

.tab-dot.online {
  background: var(--success);
}

.tab-dot.offline {
  background: var(--text-muted);
}

.tab-name {
  font-weight: 600;
}

.tab-meta {
  font-size: 0.75rem;
  opacity: 0.8;
}
</style>
