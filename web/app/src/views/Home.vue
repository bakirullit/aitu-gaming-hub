<template>
  <div class="home-page">
    <Navbar />

    <!-- HERO BENTO SECTION -->
    <section class="hero-section">
      <div class="hero-container">
        <div class="hero-grid">
          <div class="hero-main">
            <div class="section-kicker">ASTANA IT UNIVERSITY ESPORTS</div>
            <h1 class="hero-title">
              ТУРНИРНАЯ ПЛАТФОРМА <br />
              <span class="accent-text">AITU GAMING HUB</span>
            </h1>
            <p class="hero-description">
              Официальный киберспортивный клуб AITU. Регулярные LAN и онлайн-турниры по CS2, Dota 2, Valorant и MLBB, верификация студентов через штрихкод и кампусный Minecraft-сервер.
            </p>

            <div class="hero-cta-group">
              <router-link to="/tournaments" class="btn-primary-hero">
                <Trophy :size="16" />
                <span>Смотреть турниры</span>
              </router-link>

              <a
                href="https://t.me/aitu_gaming_bot"
                target="_blank"
                rel="noopener noreferrer"
                class="btn-secondary-hero"
              >
                <Send :size="16" />
                <span>Запустить бота</span>
              </a>

              <router-link to="/about" class="btn-ghost-hero">
                <span>Структура клуба</span>
                <ArrowRight :size="15" />
              </router-link>
            </div>
          </div>

          <!-- Right Tactical Telemetry Panel -->
          <div class="hero-telemetry">
            <template v-if="showClubTelemetry">
              <div class="telemetry-header">
                <span class="telemetry-label">CLUB TELEMETRY</span>
                <span class="telemetry-status">
                  <span class="dot-live"></span>
                  SEASON 2026
                </span>
              </div>

              <div class="telemetry-stats">
                <div class="t-stat">
                  <span class="t-num">1,200+</span>
                  <span class="t-lbl">Участников</span>
                </div>
                <div class="t-stat">
                  <span class="t-num">45+</span>
                  <span class="t-lbl">Турниров</span>
                </div>
                <div class="t-stat">
                  <span class="t-num">8</span>
                  <span class="t-lbl">Дисциплин</span>
                </div>
                <div class="t-stat">
                  <span class="t-num">1.5M+ ₸</span>
                  <span class="t-lbl">Призовой фонд</span>
                </div>
              </div>
            </template>

            <div class="telemetry-server">
              <div class="server-row">
                <span class="server-key">MINECRAFT SMP</span>
                <span class="server-ver">Create 1.21.1</span>
              </div>
              <div class="ip-copy-row">
                <code class="ip-code">mc.aitu-gaming.y-not-devs.com</code>
                <button class="btn-copy-sm" @click="copyIp">
                  <Check v-if="copied" :size="14" />
                  <Copy v-else :size="14" />
                  <span>{{ copied ? 'Скопировано' : 'Копировать' }}</span>
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- DISCIPLINES BENTO GRID -->
    <section class="section">
      <div class="section-container">
        <div class="section-head">
          <div>
            <div class="section-kicker">АКТИВНЫЕ НАПРАВЛЕНИЯ</div>
            <h2 class="section-title">Дисциплины клуба</h2>
          </div>
          <router-link to="/tournaments" class="head-link">
            <span>Все турниры</span>
            <ArrowUpRight :size="15" />
          </router-link>
        </div>

        <div class="disciplines-bento">
          <div class="game-card featured">
            <div class="game-top">
              <GameLogo discipline="CS2" :size="36" />
              <span class="game-badge accent">TIER 1</span>
            </div>
            <h3 class="game-name">Counter-Strike 2</h3>
            <p class="game-desc">Регулярные 5v5 чемпионаты и еженедельные 2v2 Wingman турниры.</p>
            <div class="game-meta">
              <span>LAN & Online</span>
              <span>74+ команд</span>
            </div>
          </div>

          <div class="game-card">
            <div class="game-top">
              <GameLogo discipline="DOTA2" :size="36" />
              <span class="game-badge">TIER 1</span>
            </div>
            <h3 class="game-name">Dota 2</h3>
            <p class="game-desc">Межфакультетские турниры и отборы в сборную университета на республиканские лиги.</p>
            <div class="game-meta">
              <span>Captains Draft</span>
              <span>5v5</span>
            </div>
          </div>

          <div class="game-card">
            <div class="game-top">
              <GameLogo discipline="VALORANT" :size="36" />
              <span class="game-badge">TIER 1</span>
            </div>
            <h3 class="game-name">Valorant</h3>
            <p class="game-desc">Внутренние спарринги, ранговые таблицы и трансляции плей-офф.</p>
            <div class="game-meta">
              <span>Best of 3</span>
              <span>5v5</span>
            </div>
          </div>

          <div class="game-card">
            <div class="game-top">
              <GameLogo discipline="MLBB" :size="36" />
              <span class="game-badge">MOBILE</span>
            </div>
            <h3 class="game-name">Mobile Legends: BB</h3>
            <p class="game-desc">Массовая мобильная MOBA: быстрые кубки и студенческие отборочные.</p>
            <div class="game-meta">
              <span>5v5 Mobile</span>
              <span>Fast Cups</span>
            </div>
          </div>

          <div class="game-card">
            <div class="game-top">
              <GameLogo discipline="FIFA" :size="36" />
              <span class="game-badge">CONSOLE</span>
            </div>
            <h3 class="game-name">EA Sports FC 24</h3>
            <p class="game-desc">LAN-турниры на PlayStation 5 в кампусе университета.</p>
            <div class="game-meta">
              <span>PS5 LAN</span>
              <span>1v1</span>
            </div>
          </div>

          <div class="game-card">
            <div class="game-top">
              <div class="mc-icon-box"><Server :size="20" /></div>
              <span class="game-badge">SERVER</span>
            </div>
            <h3 class="game-name">AITU Minecraft SMP</h3>
            <p class="game-desc">Кампусный сервер с Telegram Whitelist, голосовым чатом и защитой приватов.</p>
            <div class="game-meta">
              <span>NeoForge 1.21.1</span>
              <span>Whitelist Only</span>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- ONBOARDING PIPELINE -->
    <section class="section pipeline-section">
      <div class="section-container">
        <div class="section-head">
          <div>
            <div class="section-kicker">РЕГИСТРАЦИЯ И ДОПУСК</div>
            <h2 class="section-title">Как попасть на турнир</h2>
          </div>
        </div>

        <div class="steps-grid">
          <div class="step-card">
            <div class="step-num">01</div>
            <h3 class="step-title">Запуск Telegram-бота</h3>
            <p class="step-desc">
              Откройте <code>@aitu_gaming_bot</code>. Бот отвечает за регистрацию, уведомления о матчах и доступ к серверу.
            </p>
          </div>

          <div class="step-card">
            <div class="step-num">02</div>
            <h3 class="step-title">Верификация студента</h3>
            <p class="step-desc">
              Укажите 6-значный штрихкод AITU и подтвердите одноразовый код с почты <code>@astanait.edu.kz</code>.
            </p>
          </div>

          <div class="step-card">
            <div class="step-num">03</div>
            <h3 class="step-title">Привязка Steam</h3>
            <p class="step-desc">
              Авторизуйтесь через официальный Valve Steam OpenID для подтверждения игрового профиля и проверки VAC.
            </p>
          </div>

          <div class="step-card accent-border">
            <div class="step-num">04</div>
            <h3 class="step-title">Участие в сетке</h3>
            <p class="step-desc">
              Подайте заявку на ближайший турнир в расписании и следите за статусом команды.
            </p>
          </div>
        </div>
      </div>
    </section>

    <!-- BOTTOM CTA -->
    <section class="cta-section">
      <div class="section-container">
        <div class="cta-box">
          <div>
            <div class="section-kicker">СЛЕДУЮЩИЙ МАТЧ</div>
            <h2 class="cta-title">Готовы к регистрации?</h2>
            <p class="cta-desc">Проверьте открытые турниры сезона или запустите Telegram-бота для верификации.</p>
          </div>
          <div class="cta-buttons">
            <router-link to="/tournaments" class="btn-primary-hero">
              <Trophy :size="16" />
              <span>Расписание турниров</span>
            </router-link>
            <a href="https://t.me/aitu_gaming_bot" target="_blank" rel="noopener noreferrer" class="btn-secondary-hero">
              <Send :size="16" />
              <span>Открыть бота</span>
            </a>
          </div>
        </div>
      </div>
    </section>

    <Footer />
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { Trophy, Send, ArrowRight, ArrowUpRight, Copy, Check, Server } from 'lucide-vue-next'
import Navbar from '../components/Navbar.vue'
import Footer from '../components/Footer.vue'
import GameLogo from '../components/GameLogo.vue'

const showClubTelemetry = false
const copied = ref(false)

const copyIp = async () => {
  try {
    await navigator.clipboard.writeText('mc.aitu-gaming.y-not-devs.com')
    copied.value = true
    setTimeout(() => {
      copied.value = false
    }, 2500)
  } catch (err) {
    console.error('Copy failed:', err)
  }
}
</script>

<style scoped>
.home-page {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  background-color: var(--bg-color);
  color: var(--text-primary);
}

.hero-section {
  padding: 56px 24px 48px;
  border-bottom: 1px solid var(--surface-border);
  background: var(--bg-color);
}

.hero-container,
.section-container {
  max-width: 1280px;
  margin: 0 auto;
}

.hero-grid {
  display: grid;
  grid-template-columns: 1.35fr 1fr;
  gap: 32px;
  align-items: center;
}

.hero-title {
  font-size: clamp(28px, 4vw, 46px);
  font-weight: 800;
  line-height: 1.1;
  letter-spacing: -0.02em;
  margin: 12px 0 18px;
  color: var(--text-primary);
}

.accent-text {
  color: var(--accent);
}

.hero-description {
  font-size: 15px;
  line-height: 1.65;
  color: var(--text-secondary);
  max-width: 580px;
  margin-bottom: 28px;
}

.hero-cta-group {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 12px;
}

.btn-primary-hero {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  background: var(--accent);
  color: #ffffff;
  font-size: 13px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  padding: 12px 20px;
  border-radius: var(--radius-sm);
  transition: background 150ms ease;
}

.btn-primary-hero:hover {
  background: var(--accent-hover);
}

.btn-secondary-hero {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  background: var(--surface-bg);
  color: var(--text-primary);
  border: 1px solid var(--surface-border);
  font-size: 13px;
  font-weight: 600;
  padding: 12px 18px;
  border-radius: var(--radius-sm);
  transition: background 150ms ease, border-color 150ms ease;
}

.btn-secondary-hero:hover {
  background: var(--surface-hover);
  border-color: var(--surface-border-hover);
}

.btn-ghost-hero {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  color: var(--text-secondary);
  font-size: 13px;
  font-weight: 600;
  padding: 10px 12px;
  transition: color 150ms ease;
}

.btn-ghost-hero:hover {
  color: var(--text-primary);
}

/* Telemetry Card */
.hero-telemetry {
  background: var(--surface-bg);
  border: 1px solid var(--surface-border);
  border-radius: var(--radius-lg);
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.telemetry-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding-bottom: 12px;
  border-bottom: 1px solid var(--surface-border);
}

.telemetry-label {
  font-family: var(--font-mono);
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.1em;
  color: var(--text-muted);
}

.telemetry-status {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-family: var(--font-mono);
  font-size: 11px;
  font-weight: 600;
  color: var(--success);
}

.dot-live {
  width: 6px;
  height: 6px;
  border-radius: 2px;
  background: var(--success);
}

.telemetry-stats {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 12px;
}

.t-stat {
  background: var(--bg-color);
  border: 1px solid var(--surface-border);
  border-radius: var(--radius-sm);
  padding: 12px 14px;
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.t-num {
  font-family: var(--font-mono);
  font-size: 20px;
  font-weight: 700;
  color: var(--text-primary);
}

.t-lbl {
  font-size: 11px;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: var(--text-muted);
}

.telemetry-server {
  background: var(--bg-color);
  border: 1px solid var(--surface-border);
  border-radius: var(--radius-sm);
  padding: 12px 14px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.server-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-family: var(--font-mono);
  font-size: 11px;
}

.server-key {
  color: var(--accent);
  font-weight: 700;
}

.server-ver {
  color: var(--text-muted);
}

.ip-copy-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
}

.ip-code {
  font-size: 12px;
  color: var(--text-primary);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.btn-copy-sm {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 5px 10px;
  border-radius: var(--radius-sm);
  background: var(--surface-hover);
  border: 1px solid var(--surface-border);
  color: var(--text-primary);
  font-size: 11px;
  font-weight: 600;
  flex-shrink: 0;
  transition: border-color 150ms ease;
}

.btn-copy-sm:hover {
  border-color: var(--accent-border);
}

/* Sections */
.section {
  padding: 52px 24px;
}

.pipeline-section {
  background: var(--surface-bg);
  border-top: 1px solid var(--surface-border);
  border-bottom: 1px solid var(--surface-border);
}

.section-head {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 16px;
  margin-bottom: 24px;
}

.section-title {
  font-size: 24px;
  font-weight: 700;
  margin-top: 6px;
  color: var(--text-primary);
}

.head-link {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  font-family: var(--font-mono);
  font-size: 12px;
  font-weight: 600;
  text-transform: uppercase;
  color: var(--accent);
}

.disciplines-bento {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 14px;
}

.game-card {
  background: var(--surface-bg);
  border: 1px solid var(--surface-border);
  border-radius: var(--radius-md);
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 10px;
  transition: border-color 150ms ease, background 150ms ease;
}

.game-card:hover {
  background: var(--surface-hover);
  border-color: var(--accent-border);
}

.game-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.mc-icon-box {
  width: 36px;
  height: 36px;
  border-radius: var(--radius-sm);
  background: var(--surface-elevated);
  color: var(--success);
  display: flex;
  align-items: center;
  justify-content: center;
}

.game-badge {
  font-family: var(--font-mono);
  font-size: 10px;
  font-weight: 700;
  padding: 3px 7px;
  border-radius: 3px;
  background: var(--bg-color);
  border: 1px solid var(--surface-border);
  color: var(--text-secondary);
}

.game-badge.accent {
  background: var(--accent-subtle);
  border-color: var(--accent-border);
  color: var(--accent);
}

.game-name {
  font-size: 16px;
  font-weight: 700;
  color: var(--text-primary);
}

.game-desc {
  font-size: 13px;
  line-height: 1.5;
  color: var(--text-secondary);
  flex: 1;
}

.game-meta {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding-top: 10px;
  border-top: 1px solid var(--surface-border);
  font-family: var(--font-mono);
  font-size: 11px;
  color: var(--text-muted);
}

.steps-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 14px;
}

.step-card {
  background: var(--bg-color);
  border: 1px solid var(--surface-border);
  border-radius: var(--radius-md);
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.step-card.accent-border {
  border-color: var(--accent-border);
}

.step-num {
  font-family: var(--font-mono);
  font-size: 13px;
  font-weight: 700;
  color: var(--accent);
}

.step-title {
  font-size: 15px;
  font-weight: 700;
  color: var(--text-primary);
}

.step-desc {
  font-size: 13px;
  line-height: 1.55;
  color: var(--text-secondary);
}

.step-desc code {
  color: var(--text-primary);
  background: var(--surface-bg);
  padding: 1px 5px;
  border-radius: 3px;
  font-size: 12px;
}

.cta-section {
  padding: 48px 24px;
}

.cta-box {
  background: var(--surface-bg);
  border: 1px solid var(--surface-border);
  border-left: 3px solid var(--accent);
  border-radius: var(--radius-md);
  padding: 28px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 24px;
  flex-wrap: wrap;
}

.cta-title {
  font-size: 22px;
  font-weight: 700;
  margin: 6px 0;
}

.cta-desc {
  font-size: 14px;
  color: var(--text-secondary);
}

.cta-buttons {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
}

@media (max-width: 960px) {
  .hero-grid {
    grid-template-columns: 1fr;
  }
  .disciplines-bento {
    grid-template-columns: repeat(2, 1fr);
  }
  .steps-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 640px) {
  .disciplines-bento,
  .steps-grid {
    grid-template-columns: 1fr;
  }
}
</style>
