<template>
  <div class="lootbox-page">
    <!-- Header bar -->
    <header class="tma-header">
      <div class="brand">
        <span class="hub-badge">AITU GAMING HUB</span>
        <span class="season-badge">SEASON 2026</span>
      </div>
      <button v-if="canClose" @click="closeWebApp" class="close-btn" title="Закрыть">
        <X :size="16" />
      </button>
    </header>

    <div class="content-container">
      <div v-if="errorText" class="error-banner">
        <span>{{ errorText }}</span>
        <button @click="errorText = ''" class="btn-close-error"><X :size="14" /></button>
      </div>

      <!-- Loading state -->
      <div v-if="loading" class="state-box">
        <div class="cyber-spinner"></div>
        <p class="loading-label">Синхронизация профиля...</p>
      </div>

      <!-- No role assigned -->
      <div v-else-if="!status.has_role" class="state-box empty-state">
        <div class="empty-icon"><Shield :size="28" /></div>
        <h2>Привет, {{ status.first_name }}</h2>
        <p class="desc">
          Вам пока не назначена роль стаффа в AITU Gaming.
          Роли распределяются администрацией клуба после отбора.
        </p>
        <button class="action-btn secondary" @click="closeWebApp">Вернуться в Hub</button>
      </div>

      <!-- Case not opened yet -->
      <div v-else-if="!revealed" class="case-stage">
        <div class="intro-text">
          <span class="case-rarity-pill">CLASSIFIED CASE</span>
          <h1 class="headline">Вам назначена роль в клубе</h1>
          <p class="sub-headline">Откройте наградной кейс AITU Hub, чтобы активировать должность и допуск.</p>
        </div>

        <!-- Tactical Mystery Box -->
        <div
          class="case-viewport"
          :class="{ 'shaking-intense': isOpening }"
          @click="!isOpening && handleOpen()"
        >
          <div class="case-platform"></div>
          <div class="case-box">
            <div class="case-lid">
              <div class="lid-stripe"></div>
              <div class="lock-seal"><Lock :size="16" /></div>
            </div>
            <div class="case-body">
              <div class="case-insignia">AITU</div>
              <div class="case-details">STAFF PASS</div>
            </div>
          </div>
        </div>

        <button
          class="claim-btn"
          :disabled="isOpening"
          @click="handleOpen"
        >
          <span v-if="!isOpening" class="btn-text">
            <Zap :size="16" />
            <span>Открыть кейс</span>
          </span>
          <span v-else class="btn-text opening">Открываем…</span>
        </button>

        <p class="tap-hint">Нажмите на кнопку или на кейс</p>
      </div>

      <!-- Role Revealed Screen -->
      <div v-else class="reveal-stage fade-scale-in">
        <div class="role-card" :class="getRoleRarity(result.staff_role)">
          <div class="card-top-bar">
            <span class="org-name">AITU ESPORTS CLUB</span>
            <span class="rarity-label">{{ getRarityLabel(result.staff_role) }}</span>
          </div>

          <div class="role-icon-wrapper">
            <component :is="getRoleIconComponent(result.staff_role)" :size="32" />
          </div>

          <span class="reveal-greeting">Допуск подтверждён, {{ status.first_name }}</span>
          <h2 class="role-main-title">{{ result.role_title }}</h2>

          <div v-if="result.discipline" class="discipline-badge">
            <span class="disc-label">Дисциплина</span>
            <span class="disc-value">{{ result.discipline.toUpperCase() }}</span>
          </div>

          <div class="card-footer-info">
            <div class="badge-status">
              <span class="dot-online"></span>
              Доступ активирован
            </div>
            <span class="date-stamp" v-if="result.revealed_at">{{ formatDate(result.revealed_at) }}</span>
          </div>
        </div>

        <div class="card-actions">
          <button class="action-btn primary" @click="closeWebApp">
            <Check :size="16" />
            <span>Принять и вернуться в Hub</span>
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import axios from 'axios'
import {
  X,
  Shield,
  Lock,
  Zap,
  Check,
  Swords,
  ClipboardList,
  Smartphone,
  Palette,
  Mic,
  Video,
  MessageSquare,
  Crown,
  Award,
} from 'lucide-vue-next'

const loading = ref(true)
const isOpening = ref(false)
const revealed = ref(false)

const status = ref({
  has_role: false,
  is_revealed: false,
  first_name: '',
  staff_role: null,
  role_title: null,
  discipline: null,
})

const result = ref({
  staff_role: '',
  role_title: '',
  discipline: null,
  revealed_at: null,
})

const canClose = computed(() => !!window.Telegram?.WebApp)
const errorText = ref('')

const getAuthHeaders = () => {
  const headers = {}
  const token = localStorage.getItem('access_token')
  if (token) {
    headers['Authorization'] = `Bearer ${token}`
  }
  if (window.Telegram?.WebApp?.initData) {
    headers['X-Telegram-Init-Data'] = window.Telegram.WebApp.initData
  }
  return headers
}

const fetchStatus = async () => {
  loading.value = true
  try {
    const res = await axios.get('/api/v1/lootbox/status', {
      headers: getAuthHeaders(),
    })
    status.value = res.data
    if (res.data.is_revealed && res.data.staff_role) {
      result.value = {
        staff_role: res.data.staff_role,
        role_title: res.data.role_title || res.data.staff_role,
        discipline: res.data.discipline,
      }
      revealed.value = true
    }
  } catch (err) {
    console.error('Failed to load lootbox status:', err)
  } finally {
    loading.value = false
  }
}

const handleOpen = async () => {
  if (isOpening.value) return
  isOpening.value = true

  // Haptic Feedback start
  if (window.Telegram?.WebApp?.HapticFeedback) {
    try {
      window.Telegram.WebApp.HapticFeedback.impactOccurred('heavy')
    } catch (e) {
      console.debug('Haptic error:', e)
    }
  }

  try {
    const res = await axios.post('/api/v1/lootbox/open', {}, {
      headers: getAuthHeaders(),
    })

    // Rhythmic haptics during 2.2s opening
    setTimeout(() => {
      if (window.Telegram?.WebApp?.HapticFeedback) {
        window.Telegram.WebApp.HapticFeedback.impactOccurred('medium')
      }
    }, 700)

    setTimeout(() => {
      if (window.Telegram?.WebApp?.HapticFeedback) {
        window.Telegram.WebApp.HapticFeedback.impactOccurred('heavy')
      }
    }, 1400)

    setTimeout(() => {
      result.value = res.data
      isOpening.value = false
      revealed.value = true

      if (window.Telegram?.WebApp?.HapticFeedback) {
        window.Telegram.WebApp.HapticFeedback.notificationOccurred('success')
      }
    }, 2200)
  } catch (err) {
    isOpening.value = false
    const msg = err.response?.data?.detail || 'Не удалось открыть кейс. Попробуйте снова.'
    errorText.value = msg
  }
}

const getRoleRarity = (role) => {
  const r = (role || '').toLowerCase()
  if (['head_admin', 'president', 'vice_president'].includes(r)) return 'mythical-gold'
  if (['discipline_admin', 'manager'].includes(r)) return 'covert-crimson'
  if (['designer', 'commentator', 'streamer'].includes(r)) return 'classified-purple'
  return 'restricted-blue'
}

const getRarityLabel = (role) => {
  const r = (role || '').toLowerCase()
  if (['head_admin', 'president', 'vice_president'].includes(r)) return 'LEGENDARY TIER'
  if (['discipline_admin', 'manager'].includes(r)) return 'COVERT TIER'
  if (['designer', 'commentator', 'streamer'].includes(r)) return 'SPECIALIST TIER'
  return 'OFFICIAL STAFF'
}

const getRoleIconComponent = (role) => {
  const r = (role || '').toLowerCase()
  const map = {
    discipline_admin: Swords,
    manager: ClipboardList,
    smm: Smartphone,
    designer: Palette,
    commentator: Mic,
    streamer: Video,
    discord_admin: MessageSquare,
    head_admin: Shield,
    president: Crown,
    vice_president: Award,
  }
  return map[r] || Zap
}

const formatDate = (isoString) => {
  if (!isoString) return ''
  try {
    const d = new Date(isoString)
    return d.toLocaleDateString('ru-RU', { day: '2-digit', month: 'short', year: 'numeric' })
  } catch {
    return ''
  }
}

const closeWebApp = () => {
  if (window.Telegram?.WebApp) {
    window.Telegram.WebApp.close()
  } else {
    window.location.href = '/'
  }
}

onMounted(() => {
  if (window.Telegram?.WebApp) {
    window.Telegram.WebApp.ready()
    window.Telegram.WebApp.expand()
  }
  fetchStatus()
})
</script>

<style scoped>
.lootbox-page {
  position: relative;
  min-height: 100%;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  background: radial-gradient(ellipse 80% 55% at 50% 45%, var(--ink-800) 0%, var(--ink-900) 75%);
  padding-bottom: var(--sab);
}

.tma-header {
  position: relative;
  z-index: 2;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: calc(0.9rem + var(--sat)) 1.1rem 0.9rem;
  border-bottom: 1px solid var(--surface-border);
}

.brand {
  display: flex;
  align-items: stretch;
}

.hub-badge {
  display: inline-flex;
  align-items: center;
  padding: 0.35rem 0.7rem;
  font-family: var(--font-display);
  font-size: 1.1rem;
  font-weight: 800;
  color: var(--ink-900);
  background: var(--chalk);
}

.season-badge {
  display: inline-flex;
  align-items: center;
  padding: 0.35rem 0.8rem 0.35rem 0.6rem;
  font-size: 0.75rem;
  font-weight: 700;
  color: #fff;
  background: var(--signal);
  clip-path: polygon(0 0, 100% 0, calc(100% - 8px) 100%, 0 100%);
}

.close-btn {
  width: 38px;
  height: 38px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  color: var(--text-secondary);
  box-shadow: inset 0 0 0 1px var(--ink-600);
}

.content-container {
  position: relative;
  z-index: 1;
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: center;
  width: 100%;
  max-width: 480px;
  margin: 0 auto;
  padding: 1.5rem 1.25rem 2rem;
}

.error-banner {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 0.75rem;
  padding: 0.75rem 0.9rem;
  margin-bottom: 1rem;
  font-size: 0.88rem;
  color: var(--danger);
  background: var(--danger-subtle);
  box-shadow: inset 3px 0 0 var(--danger);
}

.btn-close-error {
  color: var(--danger);
  flex-shrink: 0;
}

.state-box {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 1rem;
  text-align: center;
}

.cyber-spinner {
  width: 44px;
  height: 44px;
  border: 3px solid var(--ink-600);
  border-top-color: var(--signal);
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.loading-label {
  font-size: 0.92rem;
  color: var(--text-secondary);
}

.empty-icon {
  width: 64px;
  height: 64px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  color: var(--text-secondary);
  background: var(--ink-800);
  border: 1px solid var(--surface-border);
}

.empty-state h2 {
  font-size: 2.4rem;
  font-weight: 900;
  text-transform: uppercase;
  color: var(--chalk);
}

.desc {
  max-width: 36ch;
  font-size: 0.95rem;
  line-height: 1.6;
  color: var(--text-secondary);
}

/* ---------- CASE ---------- */
.case-stage {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
}

.intro-text {
  display: flex;
  flex-direction: column;
  align-items: center;
  margin-bottom: 1.5rem;
}

.case-rarity-pill {
  display: inline-flex;
  padding: 0.3rem 0.7rem;
  font-size: 0.72rem;
  font-weight: 700;
  letter-spacing: 0.06em;
  color: var(--warning);
  background: var(--warning-subtle);
  box-shadow: inset 0 0 0 1px rgba(255, 176, 32, 0.4);
  margin-bottom: 1rem;
}

.headline {
  font-size: clamp(2.6rem, 11vw, 3.4rem);
  font-weight: 900;
  text-transform: uppercase;
  line-height: 0.9;
  color: var(--chalk);
  margin-bottom: 0.75rem;
}

.sub-headline {
  max-width: 34ch;
  font-size: 0.95rem;
  line-height: 1.55;
  color: var(--text-secondary);
}

.case-viewport {
  position: relative;
  width: 240px;
  height: 230px;
  display: flex;
  align-items: flex-end;
  justify-content: center;
  margin: 0.5rem 0 1.75rem;
  cursor: pointer;
  animation: hover-float 3.2s ease-in-out infinite;
}

.case-viewport::before {
  content: "";
  position: absolute;
  inset: -40px;
  background:
    repeating-radial-gradient(circle at 50% 55%, transparent 0 26px, rgba(160, 180, 230, 0.07) 26px 34px);
  -webkit-mask-image: radial-gradient(circle at 50% 55%, #000 40%, transparent 70%);
  mask-image: radial-gradient(circle at 50% 55%, #000 40%, transparent 70%);
  pointer-events: none;
}

@keyframes hover-float {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-8px); }
}

.case-platform {
  position: absolute;
  bottom: 0;
  width: 220px;
  height: 22px;
  background: radial-gradient(ellipse at center, rgba(var(--signal-rgb), 0.35) 0%, transparent 70%);
}

.case-box {
  position: relative;
  width: 210px;
  margin-bottom: 14px;
  filter: drop-shadow(0 20px 30px rgba(0, 0, 0, 0.5));
  transition: transform 0.3s var(--ease-out);
}

.case-viewport:hover .case-box {
  transform: scale(1.03) rotate(-1deg);
}

.case-lid {
  position: relative;
  height: 58px;
  background: var(--chalk);
  clip-path: polygon(10px 0, calc(100% - 10px) 0, 100% 100%, 0 100%);
  display: flex;
  align-items: center;
  justify-content: center;
}

.lid-stripe {
  position: absolute;
  left: 0;
  right: 0;
  top: 22px;
  height: 10px;
  background: var(--signal);
}

.lock-seal {
  position: relative;
  z-index: 1;
  width: 40px;
  height: 40px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  background: var(--ink-900);
  border: 3px solid var(--chalk);
}

.case-body {
  height: 108px;
  margin-top: 4px;
  background: var(--ink-700);
  border: 2px solid var(--ink-500);
  border-top: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 0.25rem;
}

.case-insignia {
  font-family: var(--font-display);
  font-size: 2.6rem;
  font-weight: 900;
  line-height: 0.9;
  color: var(--chalk);
}

.case-details {
  font-size: 0.72rem;
  font-weight: 700;
  letter-spacing: 0.12em;
  color: var(--signal-hot);
}

.shaking-intense {
  animation: shake 0.22s linear infinite;
}

.shaking-intense .case-platform {
  background: radial-gradient(ellipse at center, rgba(var(--signal-rgb), 0.75) 0%, transparent 70%);
}

@keyframes shake {
  0% { transform: translate(0, 0) rotate(0); }
  25% { transform: translate(-4px, 1px) rotate(-2deg); }
  50% { transform: translate(3px, -2px) rotate(1.5deg); }
  75% { transform: translate(-2px, 2px) rotate(-1deg); }
  100% { transform: translate(0, 0) rotate(0); }
}

.claim-btn {
  width: 100%;
  max-width: 340px;
  min-height: 56px;
  font-size: 1rem;
  font-weight: 700;
  color: #fff;
  background-image: linear-gradient(90deg, var(--chalk) 0 50%, var(--signal) 50% 100%);
  background-size: 205% 100%;
  background-position: 100% 0;
  clip-path: polygon(0 0, 100% 0, calc(100% - 12px) 100%, 0 100%);
  transition: background-position 0.35s var(--ease-wipe), color 0.25s ease;
}

.claim-btn:hover:not(:disabled) {
  background-position: 0 0;
  color: var(--ink-900);
}

.claim-btn:disabled {
  cursor: progress;
}

.btn-text {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 0.5rem;
}

.btn-text.opening {
  animation: blink 0.6s steps(1) infinite;
}

@keyframes blink {
  50% { opacity: 0.5; }
}

.tap-hint {
  margin-top: 0.85rem;
  font-size: 0.8rem;
  color: var(--text-muted);
}

/* ---------- REVEAL ---------- */
.reveal-stage {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 1.5rem;
}

.fade-scale-in {
  animation: reveal-in 0.7s var(--ease-out) both;
}

@keyframes reveal-in {
  from { opacity: 0; transform: scale(0.92); clip-path: inset(0 0 100% 0); }
  to { opacity: 1; transform: none; clip-path: inset(0 0 0 0); }
}

.role-card {
  --tier: var(--info);
  --tier-rgb: 90, 169, 255;
  width: 100%;
  max-width: 360px;
  background: var(--ink-850);
  border: 1px solid rgba(var(--tier-rgb), 0.45);
  box-shadow: inset 0 4px 0 var(--tier), 0 30px 60px rgba(var(--tier-rgb), 0.12);
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  padding-bottom: 1.25rem;
}

.mythical-gold { --tier: #FFB020; --tier-rgb: 255, 176, 32; }
.covert-crimson { --tier: var(--signal); --tier-rgb: var(--signal-rgb); }
.classified-purple { --tier: #A77BFF; --tier-rgb: 167, 123, 255; }
.restricted-blue { --tier: var(--info); --tier-rgb: 90, 169, 255; }

.card-top-bar {
  width: 100%;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0.85rem 1rem;
  font-size: 0.72rem;
  font-weight: 700;
  border-bottom: 1px solid var(--surface-border);
}

.org-name {
  color: var(--text-muted);
}

.rarity-label {
  color: var(--tier);
}

.role-icon-wrapper {
  width: 76px;
  height: 76px;
  margin: 1.75rem 0 1.1rem;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  color: var(--ink-900);
  background: var(--tier);
  clip-path: polygon(50% 0, 100% 25%, 100% 75%, 50% 100%, 0 75%, 0 25%);
}

.reveal-greeting {
  font-size: 0.88rem;
  color: var(--text-secondary);
  padding: 0 1rem;
}

.role-main-title {
  font-size: clamp(2.4rem, 10vw, 3rem);
  font-weight: 900;
  text-transform: uppercase;
  line-height: 0.92;
  color: var(--chalk);
  padding: 0.4rem 1rem 1rem;
}

.discipline-badge {
  display: inline-flex;
  align-items: stretch;
  margin-bottom: 1.25rem;
}

.disc-label {
  padding: 0.35rem 0.6rem;
  font-size: 0.72rem;
  font-weight: 600;
  color: var(--text-secondary);
  background: var(--ink-800);
}

.disc-value {
  padding: 0.35rem 0.75rem;
  font-family: var(--font-display);
  font-size: 1rem;
  font-weight: 800;
  color: var(--ink-900);
  background: var(--chalk);
}

.card-footer-info {
  width: calc(100% - 2rem);
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 0.9rem;
  border-top: 1px solid var(--surface-border);
  font-size: 0.8rem;
}

.badge-status {
  display: inline-flex;
  align-items: center;
  gap: 0.45rem;
  font-weight: 600;
  color: var(--success);
}

.dot-online {
  width: 8px;
  height: 8px;
  background: var(--success);
}

.date-stamp {
  color: var(--text-muted);
}

.card-actions {
  width: 100%;
  max-width: 360px;
}

.action-btn {
  width: 100%;
  min-height: 52px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 0.5rem;
  font-size: 0.95rem;
  font-weight: 700;
}

.action-btn.primary {
  color: var(--ink-900);
  background: var(--chalk);
  clip-path: polygon(0 0, 100% 0, calc(100% - 12px) 100%, 0 100%);
  transition: background 0.2s ease;
}

.action-btn.primary:hover {
  background: #fff;
}

.action-btn.secondary {
  max-width: 280px;
  color: var(--chalk);
  box-shadow: inset 0 0 0 1px var(--ink-500);
}
</style>
