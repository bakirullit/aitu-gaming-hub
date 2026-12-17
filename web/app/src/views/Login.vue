<template>
  <div class="login-container">
    <div class="login-arcs"><SignalArcs /></div>

    <div class="login-box">
      <div class="login-header">
        <router-link to="/tournaments" class="back-link">
          <ArrowLeft :size="16" />
          <span>К турнирам</span>
        </router-link>
        <img src="/logo.png" alt="AITU Gaming" class="brand-logo-login" />
        <h1 class="login-title">Вход для организаторов</h1>
        <div class="plate login-plate">
          <span class="plate-tab"><Shield :size="16" /></span>
          <span class="plate-text">Админ-консоль и staff</span>
        </div>
        <p class="subtitle">Код для входа придёт в Telegram на аккаунт организатора.</p>
      </div>

      <!-- Telegram Web App Auto-Authenticating State -->
      <div v-if="isTwaAuthenticating" class="twa-auth-box">
        <div class="loader-bars"><i></i><i></i><i></i></div>
        <p class="twa-text">Входим через Telegram…</p>
      </div>

      <!-- Telegram Web App Non-Admin Notification -->
      <div v-else-if="twaNonAdminUser" class="step">
        <div class="twa-notice-box">
          <span class="user-greeting">{{ twaNonAdminUser.first_name || 'Игрок' }}</span>
          <p class="notice-desc">Вы вошли через Telegram, но у этого аккаунта нет прав администратора.</p>
          <div class="user-pill font-mono">@{{ twaNonAdminUser.username || twaNonAdminUser.telegram_id }}</div>
        </div>
        <router-link to="/tournaments" class="btn-submit">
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
          <Send :size="17" />
          <span>Войти через Telegram</span>
        </button>

        <div v-if="hasTwaData" class="divider">
          <span>или по коду</span>
        </div>

        <div class="input-wrap">
          <label for="login-identifier">Telegram ID или @username</label>
          <input
            id="login-identifier"
            v-model="identifier"
            type="text"
            placeholder="@username или 123456789"
            @keyup.enter="requestOtp"
            class="minimal-input"
            autocomplete="username"
          />
        </div>
        <button @click="requestOtp" :disabled="loading || !identifier.trim()" class="btn-submit">
          {{ loading ? 'Отправляем код…' : 'Получить код в Telegram' }}
        </button>
        <p v-if="errorMsg" class="error-msg" role="alert">{{ errorMsg }}</p>
      </div>

      <!-- Step 2: Enter 6-digit Code -->
      <div v-else class="step">
        <div class="input-wrap">
          <label for="login-code">6-значный код из Telegram</label>
          <input
            id="login-code"
            v-model="code"
            type="text"
            placeholder="000000"
            maxlength="6"
            inputmode="numeric"
            pattern="[0-9]*"
            @keyup.enter="verifyOtp"
            class="minimal-input code-input"
            autocomplete="one-time-code"
          />
        </div>
        <button @click="verifyOtp" :disabled="loading || code.length !== 6" class="btn-submit">
          {{ loading ? 'Проверяем…' : 'Подтвердить и войти' }}
        </button>

        <p class="cooldown-text" v-if="cooldown > 0">Новый код можно запросить через {{ cooldown }} с</p>
        <button v-else @click="requestOtp" class="btn-resend">Запросить новый код</button>

        <p v-if="errorMsg" class="error-msg" role="alert">{{ errorMsg }}</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ArrowLeft, Send, Shield } from 'lucide-vue-next'
import SignalArcs from '../components/SignalArcs.vue'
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
  position: relative;
  min-height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: calc(2rem + var(--sat)) 1rem calc(2rem + var(--sab));
  overflow: hidden;
  background: radial-gradient(ellipse 70% 60% at 50% 40%, var(--ink-800) 0%, var(--ink-900) 70%);
}

.login-arcs {
  position: absolute;
  width: min(140vw, 1100px);
  aspect-ratio: 1;
  left: 50%;
  top: 50%;
  transform: translate(-50%, -50%);
  color: var(--ink-800);
  pointer-events: none;
}

.login-box {
  position: relative;
  width: 100%;
  max-width: 430px;
  background: var(--ink-850);
  border: 1px solid var(--surface-border-hover);
  box-shadow: inset 4px 0 0 var(--signal), 0 30px 80px rgba(0, 0, 0, 0.45);
  padding: 1.75rem 1.75rem 2rem 2rem;
  animation: box-in 0.6s var(--ease-out) both;
}

@keyframes box-in {
  from { opacity: 0; transform: translateY(16px); }
  to { opacity: 1; transform: none; }
}

.back-link {
  display: inline-flex;
  align-items: center;
  gap: 0.4rem;
  font-size: 0.85rem;
  color: var(--text-muted);
  margin-bottom: 1.5rem;
  transition: color 0.2s ease;
}

.back-link:hover {
  color: var(--chalk);
}

.brand-logo-login {
  display: block;
  height: 44px;
  width: auto;
  margin-bottom: 1.25rem;
}

.login-title {
  font-size: 2.6rem;
  font-weight: 900;
  text-transform: uppercase;
  line-height: 0.9;
  color: var(--chalk);
  margin-bottom: 1rem;
}

.login-plate {
  min-height: 36px;
  margin-bottom: 1rem;
}

.login-plate .plate-tab {
  width: 36px;
  padding: 0;
}

.login-plate .plate-text {
  display: flex;
  align-items: center;
  padding: 0 0.25rem 0 0.75rem;
  font-size: 0.88rem;
  font-weight: 600;
}

.subtitle {
  font-size: 0.92rem;
  line-height: 1.55;
  color: var(--text-secondary);
  margin-bottom: 1.75rem;
}

.step {
  display: flex;
  flex-direction: column;
  gap: 0.9rem;
}

.input-wrap {
  display: flex;
  flex-direction: column;
  gap: 0.45rem;
}

.input-wrap label {
  font-size: 0.85rem;
  font-weight: 500;
  color: var(--text-secondary);
}

.minimal-input {
  height: 48px;
  padding: 0 0.95rem;
  background: var(--ink-950);
  border: 1px solid var(--ink-600);
  color: var(--chalk);
  font-size: 1rem;
  transition: border-color 0.2s ease, box-shadow 0.2s ease;
}

.minimal-input::placeholder {
  color: var(--text-muted);
}

.minimal-input:focus {
  border-color: var(--chalk-dim);
  box-shadow: inset 3px 0 0 var(--signal);
}

.code-input {
  height: 64px;
  font-family: var(--font-display);
  font-size: 2.4rem;
  font-weight: 800;
  letter-spacing: 0.4em;
  text-align: center;
  padding-left: 1.2rem;
}

.btn-submit,
.btn-twa {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 0.55rem;
  min-height: 50px;
  font-size: 0.98rem;
  font-weight: 600;
  color: #fff;
  background-image: linear-gradient(90deg, var(--chalk) 0 50%, var(--signal) 50% 100%);
  background-size: 205% 100%;
  background-position: 100% 0;
  clip-path: polygon(0 0, 100% 0, calc(100% - 10px) 100%, 0 100%);
  transition: background-position 0.35s var(--ease-wipe), color 0.25s ease, opacity 0.2s ease;
}

.btn-submit:hover:not(:disabled),
.btn-twa:hover:not(:disabled) {
  background-position: 0 0;
  color: var(--ink-900);
}

.btn-twa {
  background-image: linear-gradient(90deg, var(--chalk) 0 50%, #2AABEE 50% 100%);
}

.btn-submit:disabled,
.btn-twa:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.btn-resend {
  min-height: 44px;
  font-size: 0.9rem;
  font-weight: 500;
  color: var(--text-secondary);
  box-shadow: inset 0 0 0 1px var(--ink-600);
}

.btn-resend:hover {
  color: var(--chalk);
  box-shadow: inset 0 0 0 1px var(--chalk-dim);
}

.cooldown-text {
  font-size: 0.85rem;
  text-align: center;
  color: var(--text-muted);
}

.error-msg {
  font-size: 0.88rem;
  color: var(--danger);
  background: var(--danger-subtle);
  box-shadow: inset 3px 0 0 var(--danger);
  padding: 0.7rem 0.85rem;
}

.divider {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  font-size: 0.8rem;
  color: var(--text-muted);
}

.divider::before,
.divider::after {
  content: "";
  flex: 1;
  height: 1px;
  background: var(--surface-border);
}

.twa-auth-box {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 1rem;
  padding: 1.5rem 0 0.5rem;
}

.twa-text {
  font-size: 0.92rem;
  color: var(--text-secondary);
}

.loader-bars {
  display: flex;
  gap: 5px;
  height: 28px;
  align-items: flex-end;
}

.loader-bars i {
  width: 6px;
  background: var(--signal);
  animation: bars 0.9s var(--ease-wipe) infinite;
}

.loader-bars i:nth-child(2) { animation-delay: 0.15s; }
.loader-bars i:nth-child(3) { animation-delay: 0.3s; }

@keyframes bars {
  0%, 100% { height: 30%; }
  50% { height: 100%; }
}

.twa-notice-box {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
  padding: 1rem;
  background: var(--ink-900);
  border: 1px solid var(--surface-border);
}

.user-greeting {
  font-family: var(--font-display);
  font-size: 1.8rem;
  font-weight: 800;
  text-transform: uppercase;
  color: var(--chalk);
}

.notice-desc {
  font-size: 0.9rem;
  color: var(--text-secondary);
}

.user-pill {
  align-self: flex-start;
  font-size: 0.82rem;
  padding: 0.3rem 0.6rem;
  color: var(--chalk-dim);
  background: var(--ink-800);
}

@media (max-width: 480px) {
  .login-box {
    padding: 1.5rem 1.25rem 1.75rem 1.5rem;
  }

  .login-title {
    font-size: 2.2rem;
  }
}
</style>
