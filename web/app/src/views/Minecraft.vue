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
        <button
          class="server-tab"
          :class="{ active: activeSection === 'monitoring' }"
          @click="openMonitoring"
        >
          <span class="tab-name">📈 Мониторинг</span>
        </button>
      </div>

      <template v-if="activeSection === 'monitoring'">
        <div class="monitoring-toolbar">
          <div class="server-tabs" style="margin: 0;">
            <button
              v-for="srv in serversList"
              :key="srv.server_id"
              class="server-tab"
              :class="{ active: selectedServerId === srv.server_id }"
              @click="selectedServerId = srv.server_id; fetchMonitoring()"
            >
              <span class="tab-dot" :class="srv.online ? 'online' : 'offline'" />
              <span class="tab-name">{{ srv.name }}</span>
            </button>
          </div>
          <div class="range-switch">
            <button
              v-for="r in ['24h', '7d']"
              :key="r"
              class="btn-page"
              :class="{ 'range-active': monitoringRange === r }"
              @click="monitoringRange = r; fetchMonitoring()"
            >
              {{ r === '24h' ? '24 часа' : '7 дней' }}
            </button>
            <button class="btn-page" @click="fetchMonitoring">🔄</button>
          </div>
        </div>

        <div v-if="monitoring?.alerts?.length" class="alerts-box">
          <div v-for="a in monitoring.alerts" :key="a.server_id + a.kind" class="alert-row">
            🚨 <b>{{ serverName(a.server_id) }} — {{ a.title }}</b>
            <span>{{ a.detail }}</span>
          </div>
        </div>

        <div class="monitoring-summary" v-if="monitoring">
          <div class="stat-box">
            <span class="stat-num">{{ monitoring.summary.avg_tps ?? '—' }}</span>
            <span class="stat-lbl">Средний TPS</span>
          </div>
          <div class="stat-box">
            <span class="stat-num" :class="{ 'text-danger': (monitoring.summary.min_tps ?? 20) < 15 }">
              {{ monitoring.summary.min_tps ?? '—' }}
            </span>
            <span class="stat-lbl">Минимальный TPS</span>
          </div>
          <div class="stat-box">
            <span class="stat-num">{{ monitoring.summary.peak_online }}</span>
            <span class="stat-lbl">Пик онлайна</span>
          </div>
          <div class="stat-box">
            <span class="stat-num" :class="{ 'text-danger': monitoring.backup_status.stale }">
              {{ monitoring.backup_status.last_success_at ? fmtAgo(monitoring.backup_status.last_success_at) : '—' }}
            </span>
            <span class="stat-lbl">Последний успешный бэкап</span>
          </div>
        </div>

        <div v-if="monitoringLoading && !monitoring" class="loading-overlay" style="position: static; padding: 2rem;">
          <div class="spinner"></div>
        </div>

        <div v-if="monitoring" class="charts-grid">
          <MetricChart title="TPS" :points="chartPoints('tps')" color="#22c55e" :min="0" :max="20" :threshold="15" />
          <MetricChart title="MSPT" :points="chartPoints('mspt')" color="#38bdf8" unit=" мс" :min="0" :threshold="50" />
          <MetricChart title="Игроков онлайн" :points="chartPoints('online')" color="#a78bfa" :min="0" :decimals="0" />
        </div>
        <p v-if="monitoring" class="monitoring-note">
          Точки — среднее за {{ monitoring.bucket_sec / 60 }} мин. Пунктир — порог алерта (TPS 15, MSPT 50).
          Разрывы на графике — сервер был недоступен. Данные хранятся 7 дней.
        </p>

        <div class="panel" style="margin-top: 16px;" v-if="monitoring">
          <div class="panel-header">
            <div class="header-title-wrap">
              <h3>💾 Бэкапы мира</h3>
              <span class="badge" :class="{ 'badge-danger': monitoring.backup_status.stale }">
                {{
                  !monitoring.backup_status.reported
                    ? 'сервер не сообщает о бэкапах'
                    : monitoring.backup_status.stale
                      ? `нет успешного бэкапа > ${monitoring.backup_status.max_age_hours} ч`
                      : 'в норме'
                }}
              </span>
            </div>
          </div>
          <div class="table-wrap">
            <table class="mini-table">
              <thead>
                <tr><th>Время</th><th>Статус</th><th>Размер</th><th>Сообщение</th></tr>
              </thead>
              <tbody>
                <tr v-for="b in monitoring.backups" :key="b.at">
                  <td class="font-mono">{{ fmtDateTime(b.at) }}</td>
                  <td>
                    <span :style="{ color: b.status === 'success' ? 'var(--success)' : 'var(--danger)' }">
                      {{ b.status === 'success' ? '✅ Успешно' : '❌ Ошибка' }}
                    </span>
                  </td>
                  <td>{{ b.size_mb != null ? `${b.size_mb.toFixed(1)} МБ` : '—' }}</td>
                  <td>{{ b.message || '—' }}</td>
                </tr>
                <tr v-if="!monitoring.backups.length">
                  <td colspan="4" class="empty-state">
                    Записей нет. Сервер отправляет их событием <code>backup_completed</code> (см. README).
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </template>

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
              <button type="button" class="btn-primary-mini" style="background: #dc2626;" :disabled="sendingNotify" @click="sendServerAlert('crash')">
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
                    <span class="player-nick player-link" @click="openPlayerCard(p)" title="Открыть карточку игрока">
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
                    <span class="barcode-sub">{{ p.banned_until ? `до ${fmtDateTime(p.banned_until)}` : 'навсегда' }}</span>
                  </div>
                  <span v-else class="barcode-sub">Нет</span>
                </td>
                <td class="text-right">
                  <div class="action-cell-btns" style="display: flex; gap: 6px; justify-content: flex-end;">
                    <button @click="openPlayerCard(p)" class="btn-page">Профиль</button>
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
            <label>Срок</label>
            <div class="ban-presets">
              <button
                v-for="preset in BAN_PRESETS"
                :key="preset.label"
                type="button"
                class="btn-page"
                :class="{ 'range-active': banForm.duration_minutes === preset.minutes }"
                @click="banForm.duration_minutes = preset.minutes"
              >
                {{ preset.label }}
              </button>
            </div>
            <input
              v-model.number="banForm.duration_minutes"
              type="number"
              min="1"
              placeholder="Или своё время в минутах (пусто — навсегда)"
              class="form-input"
            />
          </div>
          <div class="modal-actions">
            <button type="button" @click="banModalPlayer = null" class="btn-cancel">Отмена</button>
            <button type="submit" class="btn-submit">Забанить</button>
          </div>
        </form>
      </div>
    </div>

    <MinecraftPlayerCard
      v-if="playerCardId"
      :telegram-id="playerCardId"
      @close="playerCardId = null"
      @changed="fetchPlayers"
      @toast="showToast"
    />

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
import MetricChart from '../components/MetricChart.vue'
import MinecraftPlayerCard from '../components/MinecraftPlayerCard.vue'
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
const banForm = ref({ reason: '', duration_minutes: 1440 })
const BAN_PRESETS = [
  { label: '1 час', minutes: 60 },
  { label: '1 день', minutes: 1440 },
  { label: '7 дней', minutes: 10080 },
  { label: '30 дней', minutes: 43200 },
  { label: 'Навсегда', minutes: null },
]

const playerCardId = ref(null)
const openPlayerCard = (p) => {
  playerCardId.value = p.telegram_id
}

const monitoring = ref(null)
const monitoringRange = ref('24h')
const monitoringLoading = ref(false)

const fetchMonitoring = async () => {
  if (!selectedServerId.value) return
  monitoringLoading.value = true
  try {
    const res = await minecraftAdminApi.getMonitoring(selectedServerId.value, monitoringRange.value)
    monitoring.value = res.data
  } catch (err) {
    showToast(err.response?.data?.detail || 'Не удалось загрузить мониторинг', 'error')
  } finally {
    monitoringLoading.value = false
  }
}

const openMonitoring = () => {
  activeSection.value = 'monitoring'
  fetchMonitoring()
}

const chartPoints = (key) => (monitoring.value?.points || []).map((p) => ({ t: p.t, value: p[key] }))
const serverName = (id) => serversList.value.find((s) => s.server_id === id)?.name || id

const fmtDateTime = (iso) =>
  iso
    ? new Date(iso).toLocaleString('ru-RU', { day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit' })
    : '—'

const fmtAgo = (iso) => {
  const minutes = Math.max(0, Math.round((Date.now() - new Date(iso).getTime()) / 60000))
  if (minutes < 60) return `${minutes} мин назад`
  const hours = Math.round(minutes / 60)
  return hours < 48 ? `${hours} ч назад` : `${Math.round(hours / 24)} д назад`
}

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
  banForm.value = { reason: '', duration_minutes: 1440 }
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
.monitoring-toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
  margin-bottom: 14px;
}

.range-switch,
.ban-presets {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
}

.ban-presets {
  margin-bottom: 8px;
}

.range-active {
  border-color: #22c55e !important;
  color: #22c55e !important;
}

.monitoring-summary {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 12px;
  margin-bottom: 14px;
}

.monitoring-summary .stat-box {
  text-align: left;
  background: #12151B;
  border: 1px solid rgba(255, 255, 255, 0.07);
  border-radius: 10px;
  padding: 0.75rem 1rem;
}

.charts-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
  gap: 12px;
}

.monitoring-note {
  font-size: 0.75rem;
  color: #64748b;
  margin: 8px 0 0;
}

.alerts-box {
  border: 1px solid rgba(239, 68, 68, 0.4);
  background: rgba(239, 68, 68, 0.08);
  border-radius: 10px;
  padding: 0.75rem 1rem;
  margin-bottom: 14px;
  display: flex;
  flex-direction: column;
  gap: 6px;
  font-size: 0.85rem;
}

.alert-row {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.text-danger {
  color: #ef4444 !important;
}

.badge-danger {
  background: rgba(239, 68, 68, 0.15);
  color: #ef4444;
}

.player-link {
  cursor: pointer;
}

.player-link:hover {
  text-decoration: underline;
}

@media (max-width: 720px) {
  .monitoring-summary {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

.admin-page {
  min-height: 100vh;
  background-color: #090a0f;
  color: #f8fafc;
  padding-bottom: 4rem;
}

.page-body {
  max-width: 1500px;
  margin: 0 auto;
  padding: 1.5rem;
}

.server-status-card {
  background: #12151B;
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: 6px;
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
  background: rgba(34, 197, 94, 0.1);
  width: 56px;
  height: 56px;
  border-radius: 6px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.server-info h2 {
  margin: 0;
  font-size: 1.15rem;
  color: #f1f5f9;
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
  border-radius: 999px;
}

.status-indicator.online {
  background: rgba(34, 197, 94, 0.15);
  color: #22c55e;
}

.status-indicator.offline {
  background: rgba(255, 85, 0, 0.15);
  color: #FF5500;
}

.server-host {
  margin: 0.25rem 0 0;
  font-size: 0.8rem;
  color: #94a3b8;
}

.server-host code {
  color: #22c55e;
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
  color: #64748b;
  text-transform: uppercase;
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
  background: #12151B;
  border: 1px solid rgba(255, 255, 255, 0.07);
  border-radius: 10px;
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
  color: #f1f5f9;
}

.badge {
  font-size: 0.72rem;
  background: rgba(255, 255, 255, 0.08);
  padding: 0.1rem 0.45rem;
  border-radius: 999px;
  color: #94a3b8;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.search-mini {
  background: #090a0f;
  border: 1px solid rgba(255, 255, 255, 0.1);
  color: #f1f5f9;
  font-size: 0.78rem;
  padding: 0.35rem 0.65rem;
  border-radius: 6px;
  width: 170px;
}

.btn-primary-mini {
  background: #22c55e;
  border: none;
  color: #ffffff;
  font-weight: 600;
  font-size: 0.78rem;
  padding: 0.4rem 0.8rem;
  border-radius: 6px;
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
  color: #64748b;
  font-size: 0.7rem;
  text-transform: uppercase;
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
  color: #22c55e;
  font-family: monospace;
}

.student-col {
  display: flex;
  flex-direction: column;
}

.barcode-sub {
  font-size: 0.7rem;
  color: #64748b;
  font-family: monospace;
}

.group-tag {
  font-size: 0.72rem;
  color: #94a3b8;
  background: rgba(255, 255, 255, 0.04);
  padding: 0.1rem 0.35rem;
  border-radius: 4px;
}

.btn-kick {
  background: transparent;
  border: 1px solid rgba(255, 85, 0, 0.3);
  color: #FF5500;
  font-size: 0.72rem;
  padding: 0.25rem 0.5rem;
  border-radius: 4px;
  cursor: pointer;
}

.btn-kick:hover {
  background: rgba(255, 85, 0, 0.15);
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
  color: #64748b;
  text-transform: uppercase;
  font-weight: 600;
  letter-spacing: 0.04em;
}

.copy-field {
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: #06080d;
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: 8px;
  padding: 0.5rem 0.85rem;
  font-family: monospace;
  font-size: 0.85rem;
  color: #38bdf8;
}

.btn-copy {
  background: rgba(56, 189, 248, 0.1);
  border: 1px solid rgba(56, 189, 248, 0.3);
  color: #38bdf8;
  font-size: 0.72rem;
  padding: 0.25rem 0.6rem;
  border-radius: 4px;
  cursor: pointer;
  transition: all 0.2s ease;
}

.btn-copy:hover {
  background: rgba(56, 189, 248, 0.25);
}

.detail-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 0.85rem;
  background: rgba(255, 255, 255, 0.02);
  border: 1px solid rgba(255, 255, 255, 0.05);
  border-radius: 8px;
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
  color: #f1f5f9;
}

.detail-val.text-green {
  color: #22c55e;
}

.detail-val.text-blue {
  color: #38bdf8;
}

.bot-sync-card {
  display: flex;
  gap: 0.85rem;
  align-items: flex-start;
  background: rgba(34, 197, 94, 0.05);
  border: 1px solid rgba(34, 197, 94, 0.15);
  border-radius: 8px;
  padding: 0.85rem 1rem;
}

.sync-icon {
  font-size: 1.5rem;
  line-height: 1;
}

.sync-text strong {
  display: block;
  font-size: 0.82rem;
  color: #22c55e;
  margin-bottom: 0.25rem;
}

.sync-text p {
  margin: 0;
  font-size: 0.76rem;
  color: #94a3b8;
  line-height: 1.4;
}

.sync-text code {
  color: #38bdf8;
  background: rgba(0, 0, 0, 0.3);
  padding: 0.1rem 0.3rem;
  border-radius: 3px;
}

.quick-admin-actions {
  display: flex;
  gap: 0.75rem;
  margin-top: 0.5rem;
}

.btn-primary-action {
  flex: 1;
  background: #22c55e;
  border: none;
  color: #ffffff;
  font-weight: 600;
  font-size: 0.8rem;
  padding: 0.6rem 1rem;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.2s ease;
}

.btn-primary-action:hover {
  background: #16a34a;
}

.btn-secondary-action {
  background: rgba(255, 255, 255, 0.06);
  border: 1px solid rgba(255, 255, 255, 0.12);
  color: #f1f5f9;
  font-size: 0.8rem;
  padding: 0.6rem 0.85rem;
  border-radius: 6px;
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
  background: #12151B;
  border: 1px solid rgba(255, 255, 255, 0.12);
  border-radius: 6px;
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
  color: #f1f5f9;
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
  color: #94a3b8;
  margin-bottom: 0.35rem;
  font-weight: 500;
}

.form-input {
  width: 100%;
  background: #090a0f;
  border: 1px solid rgba(255, 255, 255, 0.1);
  color: #ffffff;
  padding: 0.5rem 0.75rem;
  border-radius: 6px;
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
  color: #94a3b8;
  padding: 0.45rem 0.85rem;
  border-radius: 6px;
  cursor: pointer;
}

.btn-submit {
  background: #22c55e;
  border: none;
  color: #ffffff;
  font-weight: 600;
  padding: 0.45rem 1rem;
  border-radius: 6px;
  cursor: pointer;
}

.pagination {
  padding: 0.65rem 1rem;
  display: flex;
  align-items: center;
  justify-content: space-between;
  border-top: 1px solid rgba(255, 255, 255, 0.06);
  font-size: 0.78rem;
  color: #64748b;
}

.page-controls {
  display: flex;
  gap: 0.4rem;
}

.btn-page {
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.08);
  color: #cbd5e1;
  font-size: 0.72rem;
  padding: 0.25rem 0.55rem;
  border-radius: 4px;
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
  border-radius: 8px;
  border: 1px solid rgba(255, 255, 255, 0.08);
  background: rgba(15, 17, 26, 0.75);
  color: #94a3b8;
  font-size: 0.85rem;
  cursor: pointer;
  transition: all 0.15s ease;
}

.server-tab:hover {
  border-color: rgba(255, 255, 255, 0.2);
  color: #e2e8f0;
}

.server-tab.active {
  background: rgba(255, 107, 0, 0.12);
  border-color: #ff6b00;
  color: #ffffff;
}

.tab-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
}

.tab-dot.online {
  background: #22c55e;
}

.tab-dot.offline {
  background: #64748b;
}

.tab-name {
  font-weight: 600;
}

.tab-meta {
  font-size: 0.75rem;
  opacity: 0.8;
}
</style>
