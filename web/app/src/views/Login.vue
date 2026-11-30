<template>
  <div class="login-container">
    <div class="login-box tactical-panel">
      <div class="login-header">
        <router-link to="/tournaments" class="back-link">
          <ArrowLeft :size="15" />
          <span>Турниры</span>
        </router-link>
        <div class="brand">
          <img src="/logo.png" alt="AITU Gaming" class="brand-logo-login" />
          <div class="brand-text">
            <h2>AITU GAMING HUB</h2>
            <span class="badge-role">ADMIN / STAFF ACCESS</span>
          </div>
        </div>
        <p class="subtitle">Вход через корпоративный Telegram-аккаунт организатора.</p>
      </div>

      <!-- Telegram Web App Auto-Authenticating State -->
      <div v-if="isTwaAuthenticating" class="twa-auth-box">
        <div class="twa-icon-box">
          <Send :size="24" />
        </div>
        <p class="twa-text">Авторизация через Telegram Web App...</p>
        <div class="minimal-spinner"></div>
      </div>

      <!-- Telegram Web App Non-Admin Notification -->
      <div v-else-if="twaNonAdminUser" class="step">
        <div class="twa-notice-box">
          <span class="user-greeting">{{ twaNonAdminUser.first_name || 'Игрок' }}</span>
          <p class="notice-desc">Вы авторизованы в Telegram Mini App, но у аккаунта нет прав администратора.</p>
          <div class="user-pill font-mono">@{{ twaNonAdminUser.username || twaNonAdminUser.telegram_id }}</div>
        </div>
        <router-link to="/tournaments" class="btn-submit text-center">
          Перейти к турнирам
        </router-link>
        <button @click="resetToManualLogin" class="btn-resend">
          Войти под другим аккаунтом
        </button>
      </div>

      <!-- Step 1: Request Code -->
      <div v-else-if="!otpSent" class="step">
        <button
          v-if="hasTwaData"
          @click="attemptTwaLogin"
          :disabled="loading"
          class="btn-twa"
        >
          <Send :size="16" />
          <span>Войти через Telegram</span>
        </button>

        <div v-if="hasTwaData" class="divider">
          <span>или по OTP-коду</span>
        </div>

        <div class="input-wrap">
          <label>Telegram ID или @username</label>
          <input
            v-model="identifier"
            type="text"
            placeholder="@username или 123456789"
            @keyup.enter="requestOtp"
            class="minimal-input"
            autocomplete="username"
          />
        </div>
        <button @click="requestOtp" :disabled="loading || !identifier.trim()" class="btn-submit">
          {{ loading ? 'Отправка...' : 'Получить код в Telegram' }}
        </button>
        <p v-if="errorMsg" class="error-msg">{{ errorMsg }}</p>
      </div>

      <!-- Step 2: Enter 6-digit Code -->
      <div v-else class="step">
        <div class="input-wrap">
          <label>6-значный код из Telegram</label>
          <input
            v-model="code"
            type="text"
            placeholder="000000"
            maxlength="6"
            inputmode="numeric"
            pattern="[0-9]*"
            @keyup.enter="verifyOtp"
            class="minimal-input code-input font-mono"
            autocomplete="one-time-code"
          />
        </div>
        <button @click="verifyOtp" :disabled="loading || code.length !== 6" class="btn-submit">
          {{ loading ? 'Проверка...' : 'Подтвердить и войти' }}
        </button>

        <p class="cooldown-text font-mono" v-if="cooldown > 0">Повторный запрос через {{ cooldown }}s</p>
        <button v-else @click="requestOtp" class="btn-resend">Запросить новый код</button>

        <p v-if="errorMsg" class="error-msg">{{ errorMsg }}</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ArrowLeft, Send } from 'lucide-vue-next'
import { authApi } from '../services/api'

const router = useRouter()

const identifier = ref('')
const code = ref('')
const otpSent = ref(false)
const loading = ref(false)
const errorMsg = ref('')
const cooldown = ref(0)
const isTwaAuthenticating = ref(false)
const twaNonAdminUser = ref(null)
const hasTwaData = ref(false)

let timer = null

const startCooldown = () => {
  cooldown.value = 60
  clearInterval(timer)
  timer = setInterval(() => {
    cooldown.value--
    if (cooldown.value <= 0) clearInterval(timer)
  }, 1000)
}

const telegramId = ref(null)

const attemptTwaLogin = async () => {
  const twa = window.Telegram?.WebApp
  if (!twa?.initData) return

  errorMsg.value = ''
  isTwaAuthenticating.value = true

  try {
    const res = await authApi.loginTelegramWebApp(twa.initData)
    if (res.data?.access_token) {
      localStorage.setItem('access_token', res.data.access_token)
      localStorage.setItem('user', JSON.stringify(res.data.user))
      window.dispatchEvent(new Event('auth-changed'))

      const isAdmin = res.data.is_admin || res.data.user?.is_admin
      if (isAdmin) {
        router.push('/admin')
      } else {
        twaNonAdminUser.value = res.data.user
      }
    }
  } catch (err) {
    console.warn('TWA login error:', err)
    errorMsg.value = err.response?.data?.detail || 'Не удалось выполнить вход через Telegram'
  } finally {
    isTwaAuthenticating.value = false
  }
}

const resetToManualLogin = () => {
  twaNonAdminUser.value = null
  otpSent.value = false
  code.value = ''
}

onMounted(() => {
  const twa = window.Telegram?.WebApp
  if (twa?.initData && twa.initData.trim() !== '') {
    hasTwaData.value = true
    attemptTwaLogin()
  }
})

const requestOtp = async () => {
  if (!identifier.value) return
  errorMsg.value = ''
  loading.value = true

  try {
    const res = await authApi.requestOtp(identifier.value)
    telegramId.value = res.data.telegram_id
    otpSent.value = true
    startCooldown()
  } catch (err) {
    errorMsg.value = err.response?.data?.detail || 'Не удалось отправить код в Telegram'
  } finally {
    loading.value = false
  }
}

const verifyOtp = async () => {
  if (code.value.length !== 6 || !telegramId.value) return
  errorMsg.value = ''
  loading.value = true

  try {
    const res = await authApi.verifyOtp(telegramId.value, code.value)
    const userObj = {
      ...(res.data.user || {}),
      is_admin: Boolean(res.data.is_admin ?? res.data.user?.is_admin),
    }
    if (!userObj.is_admin) {
      errorMsg.value = 'Доступ разрешён только администраторам клуба'
      return
    }
    localStorage.setItem('access_token', res.data.access_token)
    localStorage.setItem('user', JSON.stringify(userObj))
    window.dispatchEvent(new Event('auth-changed'))
    router.push('/admin')
  } catch (err) {
    errorMsg.value = err.response?.data?.detail || 'Неверный или устаревший код'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 100vh;
  min-height: 100dvh;
  background-color: var(--bg-color);
  padding: 20px;
}

.login-box {
  width: 100%;
  max-width: 400px;
  padding: 28px;
}

.login-header {
  margin-bottom: 24px;
}

.back-link {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  font-weight: 600;
  color: var(--text-muted);
  margin-bottom: 18px;
  transition: color 150ms ease;
}

.back-link:hover {
  color: var(--text-primary);
}

.brand {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 10px;
}

.brand-logo-login {
  width: 36px;
  height: 36px;
  object-fit: contain;
}

.brand-text h2 {
  font-size: 16px;
  font-weight: 700;
  color: var(--text-primary);
}

.badge-role {
  font-family: var(--font-mono);
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.08em;
  color: var(--accent);
}

.subtitle {
  font-size: 13px;
  color: var(--text-secondary);
}

.step {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.input-wrap {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.input-wrap label {
  font-family: var(--font-mono);
  font-size: 11px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: var(--text-secondary);
}

.minimal-input {
  width: 100%;
  padding: 10px 12px;
  background: var(--bg-color);
  border: 1px solid var(--surface-border);
  border-radius: var(--radius-sm);
  color: var(--text-primary);
  font-size: 14px;
  transition: border-color 150ms ease;
}

.minimal-input:focus {
  border-color: var(--accent);
}

.code-input {
  text-align: center;
  font-size: 22px;
  font-weight: 700;
  letter-spacing: 8px;
}

.btn-submit,
.btn-twa {
  width: 100%;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 11px 16px;
  background: var(--accent);
  color: #ffffff;
  font-size: 13px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  border-radius: var(--radius-sm);
  transition: background 150ms ease, opacity 150ms ease;
}

.btn-submit:hover:not(:disabled),
.btn-twa:hover:not(:disabled) {
  background: var(--accent-hover);
}

.btn-submit:disabled,
.btn-twa:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.btn-resend {
  color: var(--text-secondary);
  font-size: 12px;
  font-weight: 600;
  padding: 6px;
  transition: color 150ms ease;
}

.btn-resend:hover {
  color: var(--accent);
}

.cooldown-text {
  text-align: center;
  font-size: 12px;
  color: var(--text-muted);
}

.error-msg {
  font-size: 12.5px;
  color: var(--danger);
  background: var(--danger-subtle);
  border: 1px solid rgba(239, 68, 68, 0.3);
  border-radius: var(--radius-sm);
  padding: 8px 10px;
}

.divider {
  display: flex;
  align-items: center;
  gap: 10px;
  color: var(--text-muted);
  font-size: 11px;
  text-transform: uppercase;
}

.divider::before,
.divider::after {
  content: '';
  flex: 1;
  height: 1px;
  background: var(--surface-border);
}

.twa-auth-box,
.twa-notice-box {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  gap: 10px;
  padding: 16px;
  background: var(--bg-color);
  border: 1px solid var(--surface-border);
  border-radius: var(--radius-sm);
}

.twa-icon-box {
  width: 44px;
  height: 44px;
  border-radius: var(--radius-sm);
  background: var(--accent-subtle);
  color: var(--accent);
  display: flex;
  align-items: center;
  justify-content: center;
}

.twa-text,
.notice-desc {
  font-size: 13px;
  color: var(--text-secondary);
}

.user-greeting {
  font-size: 15px;
  font-weight: 700;
}

.user-pill {
  font-size: 12px;
  color: var(--accent);
  background: var(--accent-subtle);
  padding: 3px 8px;
  border-radius: var(--radius-sm);
}

.minimal-spinner {
  width: 20px;
  height: 20px;
  border: 2px solid var(--surface-border);
  border-top-color: var(--accent);
  border-radius: 50%;
  animation: spin 0.7s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}
</style>
