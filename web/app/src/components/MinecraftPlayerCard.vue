<template>
  <div class="pc-backdrop" @click.self="$emit('close')">
    <div class="pc-card">
      <div class="pc-header">
        <div>
          <h3>
            <span class="pc-nick">{{ data?.user.mc_nickname || '—' }}</span>
            <span v-if="data?.online" class="pc-online">● В игре: {{ data.online.server_name }}</span>
          </h3>
          <p class="pc-sub" v-if="data">
            <span class="mono">{{ data.user.telegram_id }}</span>
            · @{{ data.user.username || '—' }}
            <template v-if="data.user.full_name"> · {{ data.user.full_name }}</template>
            <template v-if="data.user.academic_group"> · {{ data.user.academic_group }}</template>
          </p>
        </div>
        <button class="pc-close" @click="$emit('close')">✕</button>
      </div>

      <div v-if="loading && !data" class="pc-loading"><div class="spinner"></div></div>
      <div v-else-if="error" class="pc-error">{{ error }}</div>

      <template v-else-if="data">
        <div class="pc-summary">
          <div class="pc-stat">
            <span class="pc-stat-num">{{ fmtDuration(data.stats.week_sec) }}</span>
            <span class="pc-stat-lbl">за 7 дней</span>
          </div>
          <div class="pc-stat">
            <span class="pc-stat-num">{{ fmtDuration(data.stats.total_sec) }}</span>
            <span class="pc-stat-lbl">всего · {{ data.stats.sessions_count }} сессий</span>
          </div>
          <div class="pc-stat">
            <span class="pc-stat-num">{{ data.stats.week_rank ? `#${data.stats.week_rank}` : '—' }}</span>
            <span class="pc-stat-lbl">место в топе недели</span>
          </div>
          <div class="pc-stat" :class="{ danger: data.ban.active }">
            <span class="pc-stat-num">{{ data.ban.active ? 'Забанен' : 'Нет бана' }}</span>
            <span class="pc-stat-lbl">
              <template v-if="data.ban.active">
                {{ data.ban.until ? `до ${fmtDate(data.ban.until)}` : 'навсегда' }} · {{ data.ban.reason }}
              </template>
              <template v-else>последний вход: {{ fmtDate(data.stats.last_seen_at) }}</template>
            </span>
          </div>
        </div>

        <div class="pc-actions">
          <div class="pc-action-row">
            <input v-model="kickReason" maxlength="200" placeholder="Причина кика (необязательно)" class="pc-input" />
            <button class="pc-btn warn" :disabled="busy" @click="kick">👢 Кикнуть</button>
          </div>
          <div class="pc-action-row">
            <input
              v-model="messageText"
              maxlength="256"
              placeholder="Сообщение игроку в игре (до 256 символов)"
              class="pc-input"
              @keyup.enter="sendMessage"
            />
            <button class="pc-btn" :disabled="busy || !messageText.trim()" @click="sendMessage">💬 Отправить</button>
          </div>
          <div class="pc-action-row">
            <template v-if="!data.ban.active">
              <input v-model="banReason" maxlength="255" placeholder="Причина бана" class="pc-input" />
              <select v-model="banPreset" class="pc-input pc-select">
                <option v-for="p in BAN_PRESETS" :key="p.label" :value="p.minutes">{{ p.label }}</option>
              </select>
              <input
                v-if="banPreset === 'custom'"
                v-model.number="banCustomMinutes"
                type="number"
                min="1"
                placeholder="минут"
                class="pc-input pc-minutes"
              />
              <button class="pc-btn danger" :disabled="busy" @click="ban">🔨 Забанить</button>
            </template>
            <button v-else class="pc-btn" :disabled="busy" @click="unban">✅ Снять бан</button>
          </div>
          <p class="pc-hint">Кик и сообщения доставляет сервер через API плагина/мода. Если он их ещё не поддерживает, вы увидите это в уведомлении.</p>
        </div>

        <div class="pc-tabs">
          <button
            v-for="t in tabs"
            :key="t.id"
            class="pc-tab"
            :class="{ active: tab === t.id }"
            @click="tab = t.id"
          >
            {{ t.label }} <span class="pc-count">{{ t.count }}</span>
          </button>
        </div>

        <div class="pc-body">
          <!-- Logins -->
          <template v-if="tab === 'logins'">
            <div class="pc-ips">
              <span class="pc-muted">IP-адреса{{ data.can_view_ips ? '' : ' (скрыты частично: полный IP видят только главные админы)' }}:</span>
              <code v-for="ip in data.ips" :key="ip" class="pc-ip">{{ ip }}</code>
              <span v-if="!data.ips.length" class="pc-muted">нет данных</span>
            </div>
            <ul class="pc-list">
              <li v-for="r in data.logins" :key="r.id">
                <span class="pc-time">{{ fmtDate(r.at) }}</span>
                <span>{{ r.summary }}</span>
              </li>
              <li v-if="!data.logins.length" class="pc-empty">Входов не найдено</li>
            </ul>
          </template>

          <!-- Sessions -->
          <template v-if="tab === 'sessions'">
            <table class="pc-table">
              <thead>
                <tr><th>Сервер</th><th>Начало</th><th>Конец</th><th>Длительность</th></tr>
              </thead>
              <tbody>
                <tr v-for="s in data.sessions" :key="s.started_at + s.server_id">
                  <td>{{ s.server_name }}</td>
                  <td>{{ fmtDate(s.started_at) }}</td>
                  <td>{{ s.ended_at ? fmtDate(s.ended_at) : 'в игре' }}</td>
                  <td>{{ fmtDuration(s.duration_sec) }}</td>
                </tr>
                <tr v-if="!data.sessions.length"><td colspan="4" class="pc-empty">Сессий ещё нет</td></tr>
              </tbody>
            </table>
          </template>

          <!-- Moderation -->
          <template v-if="tab === 'moderation'">
            <ul class="pc-list">
              <li v-for="r in data.moderation" :key="r.id">
                <span class="pc-time">{{ fmtDate(r.at) }}</span>
                <span>{{ r.summary }}</span>
                <span class="pc-actor">{{ r.actor }}</span>
              </li>
              <li v-if="!data.moderation.length" class="pc-empty">Банов, киков и решений по заявкам нет</li>
            </ul>
          </template>

          <!-- Access -->
          <template v-if="tab === 'access'">
            <table class="pc-table">
              <thead>
                <tr><th>Сервер</th><th>Статус</th><th>Ник</th><th>Причина заявки</th><th>Комментарий админа</th></tr>
              </thead>
              <tbody>
                <tr v-for="a in data.access" :key="a.server_id">
                  <td>{{ a.server_name }}</td>
                  <td><span class="pc-status" :class="a.status">{{ STATUS_LABELS[a.status] || a.status }}</span></td>
                  <td class="mono">{{ a.mc_nickname }} <span class="pc-muted">({{ a.platform }})</span></td>
                  <td>{{ a.request_reason || '—' }}</td>
                  <td>{{ a.review_comment || '—' }}</td>
                </tr>
                <tr v-if="!data.access.length"><td colspan="5" class="pc-empty">Заявок нет</td></tr>
              </tbody>
            </table>
            <p class="pc-muted pc-uuid">UUID: <code>{{ data.user.mc_uuid }}</code></p>
          </template>

          <!-- Nicknames -->
          <template v-if="tab === 'nicknames'">
            <ul class="pc-list">
              <li v-for="r in data.nicknames" :key="r.id">
                <span class="pc-time">{{ fmtDate(r.at) }}</span>
                <span>{{ r.summary }}</span>
              </li>
              <li v-if="!data.nicknames.length" class="pc-empty">Ник не менялся</li>
            </ul>
          </template>
        </div>
      </template>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { minecraftAdminApi } from '../services/api'

const props = defineProps({
  telegramId: { type: Number, required: true },
})
const emit = defineEmits(['close', 'changed', 'toast'])

const BAN_PRESETS = [
  { label: '1 час', minutes: 60 },
  { label: '1 день', minutes: 1440 },
  { label: '7 дней', minutes: 10080 },
  { label: '30 дней', minutes: 43200 },
  { label: 'Навсегда', minutes: null },
  { label: 'Своё время…', minutes: 'custom' },
]
const STATUS_LABELS = { approved: 'Одобрено', pending: 'Ожидает', rejected: 'Отклонено' }

const data = ref(null)
const loading = ref(false)
const error = ref('')
const busy = ref(false)
const tab = ref('logins')

const kickReason = ref('')
const messageText = ref('')
const banReason = ref('')
const banPreset = ref(1440)
const banCustomMinutes = ref(null)

const tabs = computed(() => [
  { id: 'logins', label: 'Входы и IP', count: data.value?.logins.length ?? 0 },
  { id: 'sessions', label: 'Сессии', count: data.value?.sessions.length ?? 0 },
  { id: 'moderation', label: 'Модерация', count: data.value?.moderation.length ?? 0 },
  { id: 'access', label: 'Заявки', count: data.value?.access.length ?? 0 },
  { id: 'nicknames', label: 'Смены ника', count: data.value?.nicknames.length ?? 0 },
])

const load = async () => {
  loading.value = true
  error.value = ''
  try {
    const res = await minecraftAdminApi.getPlayerDetails(props.telegramId)
    data.value = res.data
  } catch (err) {
    error.value = err.response?.data?.detail || 'Не удалось загрузить карточку игрока'
  } finally {
    loading.value = false
  }
}

const run = async (fn, okMessage) => {
  busy.value = true
  try {
    const res = await fn()
    if (res?.data && 'delivered' in res.data) {
      emit('toast', res.data.detail, res.data.delivered ? 'success' : 'error')
    } else if (okMessage) {
      emit('toast', okMessage, 'success')
    }
    await load()
    emit('changed')
    return true
  } catch (err) {
    emit('toast', err.response?.data?.detail || 'Ошибка запроса', 'error')
    return false
  } finally {
    busy.value = false
  }
}

const kick = async () => {
  if (await run(() => minecraftAdminApi.kickPlayer(props.telegramId, kickReason.value.trim() || undefined))) {
    kickReason.value = ''
  }
}

const sendMessage = async () => {
  const text = messageText.value.trim()
  if (!text) return
  if (await run(() => minecraftAdminApi.messagePlayer(props.telegramId, text))) {
    messageText.value = ''
  }
}

const ban = async () => {
  let minutes = banPreset.value
  if (minutes === 'custom') {
    minutes = Number(banCustomMinutes.value)
    if (!minutes || minutes < 1) {
      emit('toast', 'Укажите срок бана в минутах', 'error')
      return
    }
  }
  const label = minutes ? `на ${fmtDuration(minutes * 60)}` : 'навсегда'
  if (!confirm(`Забанить ${data.value?.user.mc_nickname || props.telegramId} ${label}?`)) return
  const ok = await run(
    () =>
      minecraftAdminApi.banPlayer(props.telegramId, {
        reason: banReason.value.trim() || undefined,
        duration_minutes: minutes || undefined,
      }),
    'Игрок забанен'
  )
  if (ok) banReason.value = ''
}

const unban = () => run(() => minecraftAdminApi.unbanPlayer(props.telegramId), 'Бан снят')

const fmtDate = (iso) =>
  iso
    ? new Date(iso).toLocaleString('ru-RU', {
        day: '2-digit',
        month: '2-digit',
        year: '2-digit',
        hour: '2-digit',
        minute: '2-digit',
      })
    : '—'

const fmtDuration = (sec) => {
  const s = Math.max(0, Math.floor(sec || 0))
  if (s < 60) return s ? '< 1 мин' : '0'
  const days = Math.floor(s / 86400)
  const hours = Math.floor((s % 86400) / 3600)
  const minutes = Math.floor((s % 3600) / 60)
  if (days) return hours ? `${days} д ${hours} ч` : `${days} д`
  if (hours) return minutes ? `${hours} ч ${minutes} мин` : `${hours} ч`
  return `${minutes} мин`
}

onMounted(load)
</script>

<style scoped>
.pc-backdrop {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.75);
  z-index: 210;
  display: flex;
  align-items: flex-start;
  justify-content: center;
  padding: 3vh 1rem;
  overflow-y: auto;
}

.pc-card {
  background: #12151B;
  border: 1px solid rgba(255, 255, 255, 0.12);
  border-radius: 10px;
  width: 100%;
  max-width: 920px;
  color: #e2e8f0;
}

.pc-header {
  padding: 1rem 1.25rem;
  border-bottom: 1px solid rgba(255, 255, 255, 0.06);
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 1rem;
}

.pc-header h3 {
  margin: 0;
  font-size: 1.1rem;
  display: flex;
  align-items: center;
  gap: 0.6rem;
  flex-wrap: wrap;
}

.pc-nick {
  color: #22c55e;
  font-family: monospace;
}

.pc-online {
  font-size: 0.75rem;
  color: #10b981;
  font-weight: 500;
}

.pc-sub {
  margin: 0.25rem 0 0;
  font-size: 0.8rem;
  color: #94a3b8;
}

.pc-close {
  background: none;
  border: none;
  color: #94a3b8;
  font-size: 1.1rem;
  cursor: pointer;
}

.pc-loading,
.pc-error {
  padding: 2rem;
  text-align: center;
  color: #94a3b8;
}

.pc-error {
  color: #ef4444;
}

.pc-summary {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 0.6rem;
  padding: 1rem 1.25rem 0;
}

.pc-stat {
  background: rgba(255, 255, 255, 0.03);
  border: 1px solid rgba(255, 255, 255, 0.06);
  border-radius: 8px;
  padding: 0.6rem 0.75rem;
  display: flex;
  flex-direction: column;
  gap: 0.15rem;
  min-width: 0;
}

.pc-stat.danger {
  border-color: rgba(239, 68, 68, 0.4);
}

.pc-stat.danger .pc-stat-num {
  color: #ef4444;
}

.pc-stat-num {
  font-weight: 700;
  font-size: 0.95rem;
}

.pc-stat-lbl {
  font-size: 0.72rem;
  color: #94a3b8;
  overflow: hidden;
  text-overflow: ellipsis;
}

.pc-actions {
  padding: 1rem 1.25rem 0;
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.pc-action-row {
  display: flex;
  gap: 0.5rem;
  flex-wrap: wrap;
}

.pc-input {
  flex: 1;
  min-width: 160px;
  background: #090a0f;
  border: 1px solid rgba(255, 255, 255, 0.1);
  color: #fff;
  padding: 0.45rem 0.7rem;
  border-radius: 6px;
  font-size: 0.82rem;
}

.pc-select {
  flex: 0 0 140px;
  min-width: 0;
}

.pc-minutes {
  flex: 0 0 100px;
  min-width: 0;
}

.pc-btn {
  background: rgba(255, 255, 255, 0.06);
  border: 1px solid rgba(255, 255, 255, 0.12);
  color: #e2e8f0;
  padding: 0.45rem 0.85rem;
  border-radius: 6px;
  cursor: pointer;
  font-size: 0.82rem;
  white-space: nowrap;
}

.pc-btn:disabled {
  opacity: 0.5;
  cursor: default;
}

.pc-btn.warn {
  border-color: rgba(245, 158, 11, 0.4);
  color: #f59e0b;
}

.pc-btn.danger {
  border-color: rgba(239, 68, 68, 0.45);
  color: #ef4444;
}

.pc-hint {
  margin: 0;
  font-size: 0.72rem;
  color: #64748b;
}

.pc-tabs {
  display: flex;
  gap: 0.25rem;
  padding: 1rem 1.25rem 0;
  border-bottom: 1px solid rgba(255, 255, 255, 0.06);
  flex-wrap: wrap;
}

.pc-tab {
  background: none;
  border: none;
  border-bottom: 2px solid transparent;
  color: #94a3b8;
  padding: 0.45rem 0.7rem;
  cursor: pointer;
  font-size: 0.82rem;
}

.pc-tab.active {
  color: #f8fafc;
  border-bottom-color: #22c55e;
}

.pc-count {
  font-size: 0.7rem;
  color: #64748b;
}

.pc-body {
  padding: 0.75rem 1.25rem 1.25rem;
  max-height: 46vh;
  overflow-y: auto;
}

.pc-list {
  list-style: none;
  margin: 0;
  padding: 0;
  font-size: 0.8rem;
}

.pc-list li {
  display: flex;
  gap: 0.75rem;
  padding: 0.45rem 0;
  border-bottom: 1px solid rgba(255, 255, 255, 0.04);
  align-items: baseline;
}

.pc-time {
  font-family: monospace;
  color: #64748b;
  white-space: nowrap;
}

.pc-actor {
  margin-left: auto;
  color: #94a3b8;
  white-space: nowrap;
}

.pc-ips {
  display: flex;
  gap: 0.4rem;
  flex-wrap: wrap;
  align-items: center;
  margin-bottom: 0.5rem;
  font-size: 0.78rem;
}

.pc-ip {
  background: rgba(255, 255, 255, 0.06);
  padding: 0.1rem 0.4rem;
  border-radius: 4px;
}

.pc-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.8rem;
}

.pc-table th {
  text-align: left;
  color: #64748b;
  font-size: 0.7rem;
  text-transform: uppercase;
  padding: 0.45rem 0.5rem;
  border-bottom: 1px solid rgba(255, 255, 255, 0.06);
}

.pc-table td {
  padding: 0.45rem 0.5rem;
  border-bottom: 1px solid rgba(255, 255, 255, 0.04);
}

.pc-status {
  font-size: 0.72rem;
  padding: 0.1rem 0.45rem;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.08);
}

.pc-status.approved {
  color: #10b981;
}

.pc-status.pending {
  color: #f59e0b;
}

.pc-status.rejected {
  color: #ef4444;
}

.pc-empty {
  color: #64748b;
  text-align: center;
  padding: 1rem 0;
  justify-content: center;
}

.pc-muted {
  color: #64748b;
}

.pc-uuid {
  font-size: 0.75rem;
  margin-top: 0.75rem;
}

.mono {
  font-family: monospace;
}

.spinner {
  width: 28px;
  height: 28px;
  border: 3px solid rgba(255, 255, 255, 0.1);
  border-top-color: #22c55e;
  border-radius: 50%;
  margin: 0 auto;
  animation: pc-spin 0.8s linear infinite;
}

@keyframes pc-spin {
  to {
    transform: rotate(360deg);
  }
}

@media (max-width: 720px) {
  .pc-summary {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}
</style>
