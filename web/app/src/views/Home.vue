<template>
  <div class="home-page">
    <Navbar />

    <!-- HERO SECTION -->
    <section class="hero-section">
      <div class="hero-bg-glow glow-red"></div>
      <div class="hero-bg-glow glow-blue"></div>
      <div class="hero-grid-pattern"></div>

      <div class="hero-container">
        <div class="hero-badge">
          <span class="badge-dot"></span>
          <span>Официальный киберспортивный клуб Astana IT University</span>
        </div>

        <h1 class="hero-title">
          ГДЕ РОЖДАЮТСЯ <br />
          <span class="title-gradient">ЧЕМПИОНЫ AITU</span>
        </h1>

        <p class="hero-description">
          Единая университетская киберспортивная экосистема. Участвуй в регулярных LAN и онлайн-турнирах по CS2, Dota 2, Valorant, играй на официальном сервере Minecraft и защищай честь своего факультета.
        </p>

        <div class="hero-cta-group">
          <router-link to="/tournaments" class="btn-primary-hero">
            <svg viewBox="0 0 24 24" width="18" height="18" fill="currentColor">
              <path d="M19 5h-2V3H7v2H5c-1.1 0-2 .9-2 2v1c0 2.55 1.92 4.63 4.39 4.94A5.01 5.01 0 0011 15.9V19H7v2h10v-2h-4v-3.1c1.8-.46 3.16-1.92 3.61-3.96C19.08 11.63 21 9.55 21 8V7c0-1.1-.9-2-2-2zM5 8V7h2v3.82C5.84 10.4 5 9.3 5 8zm14 0c0 1.3-.84 2.4-2 2.82V7h2v1z"/>
            </svg>
            <span>Расписание турниров</span>
          </router-link>

          <a 
            href="https://t.me/aitu_gaming_bot" 
            target="_blank" 
            rel="noopener noreferrer" 
            class="btn-secondary-hero"
          >
            <svg viewBox="0 0 24 24" width="18" height="18" fill="currentColor">
              <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm4.64 6.8c-.15 1.58-.8 5.42-1.13 7.19-.14.75-.42 1-.68 1.03-.58.05-1.02-.38-1.58-.75-.88-.58-1.38-.94-2.23-1.5-.99-.65-.35-1.01.22-1.59.15-.15 2.71-2.48 2.76-2.69a.2.2 0 00-.05-.18c-.06-.05-.14-.03-.21-.02-.09.02-1.49.95-4.22 2.79-.4.27-.76.41-1.08.4-.36-.01-1.04-.2-1.55-.37-.63-.2-1.12-.31-1.08-.66.02-.18.27-.36.75-.55 2.92-1.27 4.86-2.11 5.83-2.51 2.78-1.16 3.35-1.36 3.73-1.36.08 0 .27.02.39.12.1.08.13.19.14.27-.01.06.01.24 0 .38z"/>
            </svg>
            <span>Открыть Telegram Бот</span>
          </a>

          <router-link to="/about" class="btn-ghost-hero">
            <span>О клубе</span>
            <svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor">
              <path d="M5 12h14M12 5l7 7-7 7"/>
            </svg>
          </router-link>
        </div>

        <!-- STATS STRIP -->
        <div class="stats-strip">
          <div class="stat-card">
            <div class="stat-number">1,200+</div>
            <div class="stat-label">Студентов в сообществе</div>
          </div>
          <div class="stat-divider"></div>
          <div class="stat-card">
            <div class="stat-number">45+</div>
            <div class="stat-label">Проведенных ивентов</div>
          </div>
          <div class="stat-divider"></div>
          <div class="stat-card">
            <div class="stat-number">8</div>
            <div class="stat-label">Кибердисциплин</div>
          </div>
          <div class="stat-divider"></div>
          <div class="stat-card">
            <div class="stat-number">1.5M+ ₸</div>
            <div class="stat-label">Призовой фонд</div>
          </div>
        </div>
      </div>
    </section>

    <!-- DISCIPLINES SECTION -->
    <section class="section disciplines-section">
      <div class="section-container">
        <div class="section-header">
          <div class="section-tag">ДИСЦИПЛИНЫ КЛУБА</div>
          <h2 class="section-title">Выбирай свою игру</h2>
          <p class="section-subtitle">
            Каждое направление курируется опытными организаторами из числа студентов AITU.
          </p>
        </div>

        <div class="disciplines-grid">
          <!-- CS2 -->
          <div class="game-card cs2">
            <div class="game-card-bg"></div>
            <div class="game-badge">Tier 1</div>
            <div class="game-content">
              <div class="game-icon-box">CS2</div>
              <h3 class="game-name">Counter-Strike 2</h3>
              <p class="game-desc">Регулярные 5x5 чемпионаты, еженедельные 2v2 Wingman и воскресные открытые лиги Open Sunday.</p>
              <div class="game-meta">
                <span>🏆 LAN & Online</span>
                <span>•</span>
                <span>🔥 74+ команд</span>
              </div>
            </div>
          </div>

          <!-- Dota 2 -->
          <div class="game-card dota2">
            <div class="game-card-bg"></div>
            <div class="game-badge">Tier 1</div>
            <div class="game-content">
              <div class="game-icon-box">DOTA</div>
              <h3 class="game-name">Dota 2</h3>
              <p class="game-desc">Межфакультетские битвы за звание сильнейшей команды университета, отборы на республиканские студенческие лиги.</p>
              <div class="game-meta">
                <span>👑 Captains Draft</span>
                <span>•</span>
                <span>⚔️ 5x5</span>
              </div>
            </div>
          </div>

          <!-- Valorant -->
          <div class="game-card valorant">
            <div class="game-card-bg"></div>
            <div class="game-badge">Tier 1</div>
            <div class="game-content">
              <div class="game-icon-box">VAL</div>
              <h3 class="game-name">Valorant</h3>
              <p class="game-desc">Тактический шутер от Riot Games. Внутренние спарринги, ранговый лидерборд и трансляции плей-офф.</p>
              <div class="game-meta">
                <span>🎯 Best of 3</span>
                <span>•</span>
                <span>🔴 Spike Rush</span>
              </div>
            </div>
          </div>

          <!-- MLBB -->
          <div class="game-card mlbb">
            <div class="game-card-bg"></div>
            <div class="game-badge">Mobile</div>
            <div class="game-content">
              <div class="game-icon-box">MLBB</div>
              <h3 class="game-name">Mobile Legends</h3>
              <p class="game-desc">Самая массовая мобильная MOBA в Центральной Азии. Быстрые динамичные матчи прямо со смартфонов.</p>
              <div class="game-meta">
                <span>📱 5x5 Mobile</span>
                <span>•</span>
                <span>⚡ Быстрые кубки</span>
              </div>
            </div>
          </div>

          <!-- EA Sports FC -->
          <div class="game-card eafc">
            <div class="game-card-bg"></div>
            <div class="game-badge">Console</div>
            <div class="game-content">
              <div class="game-icon-box">FC24</div>
              <h3 class="game-name">EA Sports FC 24</h3>
              <p class="game-desc">Турниры на консолях PlayStation 5 в кампусе университета. Эмоции, живая поддержка зрителей и кубки.</p>
              <div class="game-meta">
                <span>🎮 PS5 LAN</span>
                <span>•</span>
                <span>⚽ 1v1 Ultimate</span>
              </div>
            </div>
          </div>

          <!-- Minecraft -->
          <div class="game-card minecraft">
            <div class="game-card-bg"></div>
            <div class="game-badge">Server</div>
            <div class="game-content">
              <div class="game-icon-box">MC</div>
              <h3 class="game-name">AITU Minecraft</h3>
              <p class="game-desc">Собственный студенческий сервер с Telegram Whitelist, голосовым чатом и защитой приватов.</p>
              <div class="game-meta">
                <span>⛏️ Survival 1.20+</span>
                <span>•</span>
                <span>🔐 Whitelist Only</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- MINECRAFT SERVER SPOTLIGHT BANNER -->
    <section class="section mc-banner-section">
      <div class="section-container">
        <div class="mc-banner">
          <div class="mc-banner-left">
            <div class="mc-tag">ОФИЦИАЛЬНЫЙ СЕРВЕР AITU</div>
            <h2 class="mc-title">Университетский Minecraft Survival</h2>
            <p class="mc-desc">
              Играй на выделенном сервере клуба вместе со студентами Astana IT University. Доступ строго через Telegram-бот для безопасного и дружелюбного комьюнити без гриферов.
            </p>
            <div class="mc-features">
              <div class="mc-feat-item">
                <span class="mc-check">✓</span>
                <span>Telegram 2FA & Whitelist</span>
              </div>
              <div class="mc-feat-item">
                <span class="mc-check">✓</span>
                <span>PlasmoVoice (3D Voice Chat)</span>
              </div>
              <div class="mc-feat-item">
                <span class="mc-check">✓</span>
                <span>Кастомная экономика и кланы</span>
              </div>
            </div>

            <div class="mc-actions">
              <div class="ip-box">
                <span class="ip-text">mc.aitu-gaming.y-not-devs.com</span>
                <button class="btn-copy-ip" @click="copyIp">
                  <span>{{ copied ? 'Скопировано! ✓' : 'Копировать IP' }}</span>
                </button>
              </div>
              <a href="https://t.me/aitu_gaming_bot" target="_blank" class="btn-mc-tg">
                Получить проходку в боте
              </a>
            </div>
          </div>

          <div class="mc-banner-right">
            <div class="mc-card-preview">
              <div class="server-status-pill">
                <span class="status-indicator"></span>
                <span>Сервер Онлайн • 1.20.4</span>
              </div>
              <div class="mc-cube-icon">⛏️</div>
              <div class="mc-preview-text">AITU Esports World</div>
              <div class="mc-sub-text">Vanilla+ Experience</div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- HOW IT WORKS SECTION -->
    <section class="section steps-section">
      <div class="section-container">
        <div class="section-header">
          <div class="section-tag">КАК НАЧАТЬ</div>
          <h2 class="section-title">4 простых шага к турнирам</h2>
          <p class="section-subtitle">
            Мы упростили вход в киберспорт: без длинных бумажных форм и очередей.
          </p>
        </div>

        <div class="steps-grid">
          <div class="step-card">
            <div class="step-num">01</div>
            <h3 class="step-title">Запусти бота в Telegram</h3>
            <p class="step-desc">
              Перейди в <code>@aitu_gaming_bot</code>. Он станет твоим личным кабинетом, уведомлениями о матчах и пропуском на сервер.
            </p>
          </div>

          <div class="step-card">
            <div class="step-num">02</div>
            <h3 class="step-title">Подтверди статус студента</h3>
            <p class="step-desc">
              Введи свой 6-значный штрихкод AITU и подтверди одноразовый код с университетской почты <code>@astanait.edu.kz</code>.
            </p>
          </div>

          <div class="step-card">
            <div class="step-num">03</div>
            <h3 class="step-title">Привяжи Steam аккаунт</h3>
            <p class="step-desc">
              В один клик подключи свой игровой профиль через безопасный официальный Valve Steam OpenID без передачи паролей.
            </p>
          </div>

          <div class="step-card highlight">
            <div class="step-num">04</div>
            <h3 class="step-title">Побеждай и получай призы</h3>
            <p class="step-desc">
              Регистрируй состав, следи за турнирной сеткой в реальном времени и поднимай кубки AITU Gaming Hub!
            </p>
          </div>
        </div>
      </div>
    </section>

    <!-- CALL TO ACTION BANNER -->
    <section class="cta-section">
      <div class="section-container">
        <div class="cta-box">
          <div class="cta-content">
            <h2 class="cta-title">Готов показать свой скилл?</h2>
            <p class="cta-desc">
              Присоединяйся к главному киберспортивному комьюнити университета прямо сейчас.
            </p>
            <div class="cta-buttons">
              <router-link to="/tournaments" class="btn-cta-tournaments">
                Смотреть турниры
              </router-link>
              <a href="https://t.me/aitu_gaming_bot" target="_blank" class="btn-cta-bot">
                Перейти в бота
              </a>
            </div>
          </div>
        </div>
      </div>
    </section>

    <Footer />
  </div>
</template>

<script setup>
import { ref } from 'vue'
import Navbar from '../components/Navbar.vue'
import Footer from '../components/Footer.vue'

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
  background-color: #0a0d14;
  color: #f8fafc;
}

/* HERO SECTION */
.hero-section {
  position: relative;
  overflow: hidden;
  padding: 100px 24px 70px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.06);
}

.hero-bg-glow {
  position: absolute;
  border-radius: 50%;
  filter: blur(140px);
  pointer-events: none;
  opacity: 0.35;
}

.glow-red {
  width: 500px;
  height: 500px;
  background: #ef4444;
  top: -150px;
  left: 20%;
}

.glow-blue {
  width: 450px;
  height: 450px;
  background: #6366f1;
  top: 100px;
  right: 15%;
}

.hero-grid-pattern {
  position: absolute;
  inset: 0;
  background-image: linear-gradient(rgba(255, 255, 255, 0.02) 1px, transparent 1px),
    linear-gradient(90deg, rgba(255, 255, 255, 0.02) 1px, transparent 1px);
  background-size: 50px 50px;
  pointer-events: none;
}

.hero-container {
  max-width: 1080px;
  margin: 0 auto;
  position: relative;
  z-index: 10;
  text-align: center;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.hero-badge {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  background: rgba(239, 68, 68, 0.1);
  border: 1px solid rgba(239, 68, 68, 0.3);
  padding: 6px 14px;
  border-radius: 30px;
  font-size: 13px;
  font-weight: 700;
  color: #f87171;
  margin-bottom: 24px;
  box-shadow: 0 0 20px rgba(239, 68, 68, 0.15);
}

.badge-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: #ef4444;
  box-shadow: 0 0 8px #ef4444;
  animation: pulse 1.8s infinite;
}

.hero-title {
  font-size: 56px;
  font-weight: 900;
  line-height: 1.1;
  letter-spacing: -1.5px;
  margin-bottom: 22px;
  text-transform: uppercase;
}

.title-gradient {
  background: linear-gradient(135deg, #ef4444 0%, #f97316 50%, #e11d48 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  display: inline-block;
  filter: drop-shadow(0 0 35px rgba(239, 68, 68, 0.35));
}

.hero-description {
  font-size: 17.5px;
  line-height: 1.65;
  color: #94a3b8;
  max-width: 760px;
  margin-bottom: 40px;
}

.hero-cta-group {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 16px;
  flex-wrap: wrap;
  margin-bottom: 60px;
}

.btn-primary-hero {
  display: flex;
  align-items: center;
  gap: 10px;
  background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
  color: #ffffff;
  padding: 14px 28px;
  border-radius: 12px;
  font-size: 15px;
  font-weight: 700;
  text-decoration: none;
  box-shadow: 0 4px 25px rgba(239, 68, 68, 0.4);
  transition: all 0.2s ease;
}

.btn-primary-hero:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 30px rgba(239, 68, 68, 0.55);
}

.btn-secondary-hero {
  display: flex;
  align-items: center;
  gap: 10px;
  background: rgba(56, 189, 248, 0.12);
  color: #38bdf8;
  border: 1px solid rgba(56, 189, 248, 0.3);
  padding: 14px 24px;
  border-radius: 12px;
  font-size: 15px;
  font-weight: 700;
  text-decoration: none;
  transition: all 0.2s ease;
}

.btn-secondary-hero:hover {
  background: rgba(56, 189, 248, 0.22);
  transform: translateY(-2px);
  box-shadow: 0 0 20px rgba(56, 189, 248, 0.25);
}

.btn-ghost-hero {
  display: flex;
  align-items: center;
  gap: 8px;
  background: rgba(255, 255, 255, 0.06);
  color: #e2e8f0;
  border: 1px solid rgba(255, 255, 255, 0.1);
  padding: 14px 22px;
  border-radius: 12px;
  font-size: 15px;
  font-weight: 600;
  text-decoration: none;
  transition: all 0.2s ease;
}

.btn-ghost-hero:hover {
  background: rgba(255, 255, 255, 0.12);
}

/* STATS STRIP */
.stats-strip {
  display: flex;
  align-items: center;
  justify-content: space-around;
  background: rgba(16, 20, 31, 0.8);
  border: 1px solid rgba(255, 255, 255, 0.08);
  backdrop-filter: blur(20px);
  border-radius: 20px;
  padding: 24px 32px;
  width: 100%;
  max-width: 960px;
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.4);
}

.stat-card {
  text-align: center;
}

.stat-number {
  font-size: 28px;
  font-weight: 900;
  color: #ffffff;
  letter-spacing: -0.5px;
}

.stat-label {
  font-size: 12.5px;
  color: #94a3b8;
  margin-top: 4px;
}

.stat-divider {
  width: 1px;
  height: 38px;
  background: rgba(255, 255, 255, 0.08);
}

/* SECTION BASE */
.section {
  padding: 90px 24px;
  position: relative;
}

.section-container {
  max-width: 1280px;
  margin: 0 auto;
}

.section-header {
  text-align: center;
  max-width: 680px;
  margin: 0 auto 56px;
}

.section-tag {
  font-size: 11.5px;
  font-weight: 800;
  text-transform: uppercase;
  letter-spacing: 1.5px;
  color: #ef4444;
  margin-bottom: 10px;
}

.section-title {
  font-size: 36px;
  font-weight: 800;
  letter-spacing: -0.8px;
  color: #ffffff;
  margin-bottom: 14px;
}

.section-subtitle {
  font-size: 15.5px;
  color: #94a3b8;
  line-height: 1.6;
}

/* DISCIPLINES GRID */
.disciplines-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(340px, 1fr));
  gap: 24px;
}

.game-card {
  position: relative;
  background: rgba(16, 20, 31, 0.7);
  border: 1px solid rgba(255, 255, 255, 0.07);
  border-radius: 18px;
  padding: 32px;
  overflow: hidden;
  transition: all 0.25s ease;
}

.game-card:hover {
  transform: translateY(-4px);
  border-color: rgba(239, 68, 68, 0.35);
  box-shadow: 0 15px 35px rgba(0, 0, 0, 0.5), 0 0 25px rgba(239, 68, 68, 0.15);
}

.game-badge {
  position: absolute;
  top: 24px;
  right: 24px;
  font-size: 11px;
  font-weight: 800;
  text-transform: uppercase;
  background: rgba(255, 255, 255, 0.06);
  border: 1px solid rgba(255, 255, 255, 0.1);
  padding: 4px 10px;
  border-radius: 6px;
  color: #cbd5e1;
}

.game-icon-box {
  width: 52px;
  height: 52px;
  border-radius: 14px;
  background: rgba(239, 68, 68, 0.12);
  border: 1px solid rgba(239, 68, 68, 0.25);
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 900;
  font-size: 15px;
  color: #ef4444;
  margin-bottom: 20px;
}

.game-name {
  font-size: 20px;
  font-weight: 800;
  color: #ffffff;
  margin-bottom: 10px;
}

.game-desc {
  font-size: 14px;
  line-height: 1.6;
  color: #94a3b8;
  margin-bottom: 20px;
}

.game-meta {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 12.5px;
  font-weight: 600;
  color: #64748b;
  border-top: 1px solid rgba(255, 255, 255, 0.05);
  padding-top: 16px;
}

/* MINECRAFT BANNER */
.mc-banner {
  background: linear-gradient(135deg, rgba(20, 26, 42, 0.9) 0%, rgba(13, 17, 28, 0.95) 100%);
  border: 1px solid rgba(56, 189, 248, 0.25);
  border-radius: 24px;
  padding: 56px 48px;
  display: grid;
  grid-template-columns: 1.4fr 1fr;
  gap: 48px;
  align-items: center;
  position: relative;
  overflow: hidden;
  box-shadow: 0 25px 60px rgba(0, 0, 0, 0.6), 0 0 50px rgba(56, 189, 248, 0.08);
}

.mc-tag {
  font-size: 11px;
  font-weight: 800;
  letter-spacing: 1.5px;
  color: #38bdf8;
  margin-bottom: 12px;
}

.mc-title {
  font-size: 32px;
  font-weight: 800;
  color: #ffffff;
  margin-bottom: 14px;
  letter-spacing: -0.5px;
}

.mc-desc {
  font-size: 15px;
  color: #94a3b8;
  line-height: 1.65;
  margin-bottom: 24px;
}

.mc-features {
  display: flex;
  flex-direction: column;
  gap: 10px;
  margin-bottom: 32px;
}

.mc-feat-item {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 14px;
  color: #cbd5e1;
}

.mc-check {
  color: #38bdf8;
  font-weight: 800;
}

.mc-actions {
  display: flex;
  align-items: center;
  gap: 16px;
  flex-wrap: wrap;
}

.ip-box {
  display: flex;
  align-items: center;
  gap: 12px;
  background: rgba(0, 0, 0, 0.4);
  border: 1px solid rgba(255, 255, 255, 0.1);
  padding: 8px 14px;
  border-radius: 12px;
}

.ip-text {
  font-family: monospace;
  font-size: 14px;
  color: #38bdf8;
  font-weight: 700;
}

.btn-copy-ip {
  background: rgba(56, 189, 248, 0.15);
  color: #38bdf8;
  padding: 6px 12px;
  border-radius: 8px;
  font-size: 12px;
  font-weight: 700;
  transition: all 0.2s;
}

.btn-copy-ip:hover {
  background: rgba(56, 189, 248, 0.3);
}

.btn-mc-tg {
  background: #38bdf8;
  color: #070a12;
  font-weight: 700;
  font-size: 14px;
  padding: 12px 22px;
  border-radius: 12px;
  text-decoration: none;
  transition: all 0.2s;
}

.btn-mc-tg:hover {
  background: #7dd3fc;
  transform: translateY(-2px);
}

/* MC Preview Card */
.mc-card-preview {
  background: rgba(10, 14, 24, 0.8);
  border: 1px dashed rgba(56, 189, 248, 0.3);
  border-radius: 20px;
  padding: 40px;
  text-align: center;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 16px;
}

.server-status-pill {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  background: rgba(16, 185, 129, 0.12);
  border: 1px solid rgba(16, 185, 129, 0.25);
  color: #34d399;
  font-size: 12px;
  font-weight: 700;
  padding: 5px 14px;
  border-radius: 20px;
}

.status-indicator {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: #10b981;
  box-shadow: 0 0 8px #10b981;
}

.mc-cube-icon {
  font-size: 48px;
}

.mc-preview-text {
  font-size: 18px;
  font-weight: 800;
  color: #ffffff;
}

.mc-sub-text {
  font-size: 13px;
  color: #64748b;
}

/* STEPS GRID */
.steps-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
  gap: 24px;
}

.step-card {
  background: rgba(16, 20, 31, 0.7);
  border: 1px solid rgba(255, 255, 255, 0.07);
  border-radius: 18px;
  padding: 32px;
  position: relative;
  transition: all 0.2s;
}

.step-card:hover {
  transform: translateY(-3px);
  border-color: rgba(255, 255, 255, 0.15);
}

.step-card.highlight {
  border-color: rgba(239, 68, 68, 0.4);
  background: linear-gradient(135deg, rgba(239, 68, 68, 0.08) 0%, rgba(16, 20, 31, 0.9) 100%);
}

.step-num {
  font-size: 32px;
  font-weight: 900;
  color: #ef4444;
  margin-bottom: 16px;
  letter-spacing: -1px;
}

.step-title {
  font-size: 18px;
  font-weight: 800;
  color: #ffffff;
  margin-bottom: 10px;
}

.step-desc {
  font-size: 13.5px;
  line-height: 1.6;
  color: #94a3b8;
}

.step-desc code {
  background: rgba(0, 0, 0, 0.4);
  color: #f87171;
  padding: 2px 6px;
  border-radius: 6px;
  font-size: 12px;
}

/* CTA BANNER */
.cta-section {
  padding: 40px 24px 90px;
}

.cta-box {
  background: linear-gradient(135deg, #1e1b4b 0%, #171c2b 50%, #0d111d 100%);
  border: 1px solid rgba(239, 68, 68, 0.3);
  border-radius: 24px;
  padding: 60px 32px;
  text-align: center;
  box-shadow: 0 20px 50px rgba(0, 0, 0, 0.6), 0 0 40px rgba(239, 68, 68, 0.15);
}

.cta-title {
  font-size: 38px;
  font-weight: 900;
  color: #ffffff;
  margin-bottom: 14px;
}

.cta-desc {
  font-size: 16px;
  color: #94a3b8;
  max-width: 580px;
  margin: 0 auto 32px;
}

.cta-buttons {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 16px;
  flex-wrap: wrap;
}

.btn-cta-tournaments {
  background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
  color: #ffffff;
  padding: 14px 32px;
  border-radius: 12px;
  font-size: 15px;
  font-weight: 700;
  text-decoration: none;
  box-shadow: 0 4px 25px rgba(239, 68, 68, 0.4);
  transition: all 0.2s;
}

.btn-cta-tournaments:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 30px rgba(239, 68, 68, 0.6);
}

.btn-cta-bot {
  background: rgba(255, 255, 255, 0.08);
  color: #ffffff;
  border: 1px solid rgba(255, 255, 255, 0.14);
  padding: 14px 28px;
  border-radius: 12px;
  font-size: 15px;
  font-weight: 600;
  text-decoration: none;
  transition: all 0.2s;
}

.btn-cta-bot:hover {
  background: rgba(255, 255, 255, 0.15);
}

@media (max-width: 900px) {
  .hero-title {
    font-size: 38px;
  }
  .mc-banner {
    grid-template-columns: 1fr;
    padding: 36px 24px;
  }
  .stats-strip {
    flex-direction: column;
    gap: 20px;
  }
  .stat-divider {
    display: none;
  }
}
</style>
