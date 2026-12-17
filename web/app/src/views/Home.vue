<template>
  <div class="home-page">
    <Navbar />

    <!-- HERO -->
    <section class="hero">
      <div class="hero-arcs"><SignalArcs /></div>
      <div class="wrap hero-grid">
        <div class="hero-main">
          <p class="section-kicker reveal r1">Киберспортивный клуб Astana IT University с 2019 года</p>

          <h1 class="hero-title">
            <span class="line"><span class="reveal-up r2">Играем</span></span>
            <span class="line"><span class="reveal-up r3">за AITU</span></span>
          </h1>

          <div class="hero-plate-row">
            <div class="plate hero-plate">
              <span class="plate-tab"><i class="pixel-heart beat"></i></span>
              <span class="plate-text">AITU Gaming Hub: турниры, верификация и Minecraft</span>
            </div>
          </div>

          <p class="hero-description reveal r5">
            Регулярные LAN и онлайн-турниры по CS2, Dota 2, Valorant и MLBB, верификация студентов
            по штрихкоду и кампусный Minecraft-сервер. Всё через одного Telegram-бота.
          </p>

          <div class="hero-cta-group reveal r6">
            <router-link to="/tournaments" class="btn-signal">
              <Trophy :size="17" />
              <span>Смотреть турниры</span>
            </router-link>
            <a href="https://t.me/aitu_gaming_bot" target="_blank" rel="noopener noreferrer" class="btn-line">
              <Send :size="17" />
              <span>Запустить бота</span>
            </a>
            <router-link to="/about" class="link-quiet">
              <span>Структура клуба</span>
              <ArrowRight :size="16" />
            </router-link>
          </div>
        </div>

        <!-- Server info box -->
        <aside class="server-box reveal r6" aria-label="Minecraft-сервер клуба">
          <div class="server-head">
            <span class="server-tab"><Server :size="16" /></span>
            <span class="server-name">Minecraft SMP</span>
            <span class="server-ver">Create 1.21.1</span>
          </div>
          <div class="server-body">
            <span class="server-label">Адрес сервера</span>
            <code class="ip-code">mc.aitu-gaming.y-not-devs.com</code>
            <button class="btn-copy" :class="{ done: copied }" @click="copyIp">
              <Check v-if="copied" :size="16" />
              <Copy v-else :size="16" />
              <span>{{ copied ? 'Скопировано' : 'Скопировать адрес' }}</span>
            </button>
            <p class="server-note">Вход только для студентов из whitelist. Заявка подаётся в боте.</p>
          </div>
        </aside>
      </div>
    </section>

    <!-- DISCIPLINES ROSTER -->
    <section class="section">
      <div class="wrap">
        <div class="section-head">
          <h2 class="section-title">Дисциплины клуба</h2>
          <router-link to="/tournaments" class="link-quiet">
            <span>Все турниры</span>
            <ArrowUpRight :size="16" />
          </router-link>
        </div>

        <ul class="roster">
          <li v-for="g in games" :key="g.name" class="roster-row" :class="{ featured: g.featured }">
            <div class="roster-logo">
              <GameLogo v-if="g.slug" :discipline="g.slug" :size="44" />
              <span v-else class="mc-icon-box"><Server :size="22" /></span>
            </div>
            <div class="roster-name">
              <h3>{{ g.name }}</h3>
              <span class="roster-tier">{{ g.tier }}</span>
            </div>
            <p class="roster-desc">{{ g.desc }}</p>
            <div class="roster-meta">
              <span v-for="m in g.meta" :key="m">{{ m }}</span>
            </div>
          </li>
        </ul>
      </div>
    </section>

    <!-- ONBOARDING TIMELINE (a real sequence) -->
    <section class="section steps-section">
      <div class="wrap">
        <div class="section-head">
          <h2 class="section-title">Как попасть на турнир</h2>
          <p class="section-sub">Четыре шага, около десяти минут. Всё делается в Telegram.</p>
        </div>

        <ol class="steps">
          <li class="step">
            <span class="step-num">1</span>
            <h3 class="step-title">Запустите бота</h3>
            <p class="step-desc">
              Откройте <code>@aitu_gaming_bot</code>. Через него идут регистрация, уведомления о матчах и доступ к серверу.
            </p>
          </li>
          <li class="step">
            <span class="step-num">2</span>
            <h3 class="step-title">Подтвердите, что вы студент</h3>
            <p class="step-desc">
              Введите 6-значный штрихкод AITU и код, который придёт на почту <code>@astanait.edu.kz</code>.
            </p>
          </li>
          <li class="step">
            <span class="step-num">3</span>
            <h3 class="step-title">Привяжите Steam</h3>
            <p class="step-desc">
              Вход через официальный Steam OpenID подтверждает игровой профиль и проверяет VAC.
            </p>
          </li>
          <li class="step">
            <span class="step-num">4</span>
            <h3 class="step-title">Подайте заявку</h3>
            <p class="step-desc">
              Выберите турнир в расписании и следите за статусом команды в боте.
            </p>
          </li>
        </ol>
      </div>
    </section>

    <!-- CTA BAND -->
    <section class="cta-band">
      <div class="wrap cta-inner">
        <div>
          <h2 class="cta-title">Готовы к регистрации?</h2>
          <p class="cta-desc">Посмотрите открытые турниры сезона или пройдите верификацию в боте.</p>
        </div>
        <div class="cta-buttons">
          <router-link to="/tournaments" class="btn-chalk cta-primary">
            <Trophy :size="17" />
            <span>Расписание турниров</span>
          </router-link>
          <a href="https://t.me/aitu_gaming_bot" target="_blank" rel="noopener noreferrer" class="btn-ghost-light">
            <Send :size="17" />
            <span>Открыть бота</span>
          </a>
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
import SignalArcs from '../components/SignalArcs.vue'

const copied = ref(false)

const games = [
  { slug: 'CS2', name: 'Counter-Strike 2', tier: 'Tier 1', featured: true, desc: 'Регулярные 5v5 чемпионаты и еженедельные 2v2 Wingman турниры.', meta: ['LAN и онлайн', '74+ команд'] },
  { slug: 'DOTA2', name: 'Dota 2', tier: 'Tier 1', desc: 'Межфакультетские турниры и отборы в сборную университета на республиканские лиги.', meta: ['Captains Draft', '5v5'] },
  { slug: 'VALORANT', name: 'Valorant', tier: 'Tier 1', desc: 'Внутренние спарринги, ранговые таблицы и трансляции плей-офф.', meta: ['Best of 3', '5v5'] },
  { slug: 'MLBB', name: 'Mobile Legends: BB', tier: 'Mobile', desc: 'Массовая мобильная MOBA: быстрые кубки и студенческие отборочные.', meta: ['5v5 Mobile', 'Fast Cups'] },
  { slug: 'FIFA', name: 'EA Sports FC 24', tier: 'Console', desc: 'LAN-турниры на PlayStation 5 в кампусе университета.', meta: ['PS5 LAN', '1v1'] },
  { slug: null, name: 'AITU Minecraft SMP', tier: 'Server', desc: 'Кампусный сервер с Telegram-whitelist, голосовым чатом и защитой приватов.', meta: ['NeoForge 1.21.1', 'Whitelist'] },
]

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
  min-height: 100%;
  display: flex;
  flex-direction: column;
  background: var(--bg-color);
}

/* ---------- HERO ---------- */
.hero {
  position: relative;
  overflow: hidden;
  padding: clamp(3rem, 8vw, 6.5rem) 0 clamp(3rem, 7vw, 5.5rem);
  border-bottom: 1px solid var(--surface-border);
  background: radial-gradient(ellipse 60% 80% at 88% 40%, var(--ink-800) 0%, transparent 70%);
}

.hero-arcs {
  position: absolute;
  top: 50%;
  right: -10%;
  width: min(72vw, 820px);
  aspect-ratio: 1;
  transform: translateY(-50%);
  color: var(--ink-700);
  animation: arcs-in 1.6s var(--ease-out) 0.2s both;
  pointer-events: none;
}

@keyframes arcs-in {
  from { opacity: 0; transform: translateY(-50%) rotate(-25deg) scale(0.92); }
  to { opacity: 1; transform: translateY(-50%) rotate(0) scale(1); }
}

.hero-grid {
  position: relative;
  display: grid;
  grid-template-columns: minmax(0, 1fr) 360px;
  gap: 3rem;
  align-items: end;
}

.hero-main {
  min-width: 0;
}

.hero-title {
  margin: 1.25rem 0 1.5rem;
  font-size: var(--fs-hero);
  font-weight: 900;
  line-height: 0.86;
  text-transform: uppercase;
  color: var(--chalk);
}

.hero-title .line {
  display: block;
  overflow: hidden;
  padding-bottom: 0.04em;
}

.hero-plate-row {
  margin-bottom: 1.75rem;
}

.hero-plate {
  min-height: 50px;
  max-width: 100%;
  animation: plate-wipe 0.75s var(--ease-wipe) 0.75s both;
}

.hero-plate .plate-tab {
  width: 50px;
  padding: 0;
  animation: tab-in 0.45s var(--ease-wipe) 0.55s both;
  transform-origin: left;
}

.hero-plate .pixel-heart {
  --heart: #fff;
  transform: scale(1.7);
}

.hero-plate .pixel-heart.beat {
  animation: heart-beat-lg 1.6s steps(1) infinite;
}

@keyframes heart-beat-lg {
  0%, 60% { transform: scale(1.7); }
  70% { transform: scale(2.1); }
  80% { transform: scale(1.7); opacity: 0.5; }
}

.plate-text {
  display: flex;
  align-items: center;
  padding: 0.6rem 0.25rem 0.6rem 1rem;
  font-family: var(--font-body);
  font-size: clamp(0.95rem, 1.6vw, 1.1rem);
  font-weight: 600;
  line-height: 1.3;
}

@keyframes plate-wipe {
  from { clip-path: polygon(0 0, 0 0, 0 100%, 0 100%); }
  to { clip-path: polygon(0 0, 100% 0, calc(100% - var(--cut)) 100%, 0 100%); }
}

@keyframes tab-in {
  from { transform: scaleX(0); }
  to { transform: scaleX(1); }
}

.hero-description {
  max-width: 58ch;
  font-size: 1.06rem;
  line-height: 1.65;
  color: var(--text-secondary);
  margin-bottom: 2rem;
}

.hero-cta-group {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.75rem 1rem;
}

.link-quiet {
  display: inline-flex;
  align-items: center;
  gap: 0.4rem;
  min-height: 44px;
  font-size: 0.95rem;
  font-weight: 500;
  color: var(--text-secondary);
  transition: color 0.2s ease, gap 0.25s var(--ease-out);
}

.link-quiet:hover {
  color: var(--chalk);
  gap: 0.7rem;
}

/* First-load sequence: one orchestrated moment */
.reveal {
  animation: fade-in 0.6s var(--ease-out) both;
}

.reveal-up {
  display: inline-block;
  animation: rise 0.8s var(--ease-out) both;
}

.r1 { animation-delay: 0.05s; }
.r2 { animation-delay: 0.15s; }
.r3 { animation-delay: 0.27s; }
.r5 { animation-delay: 1.05s; }
.r6 { animation-delay: 1.2s; }

@keyframes rise {
  from { transform: translateY(105%); }
  to { transform: translateY(0); }
}

@keyframes fade-in {
  from { opacity: 0; transform: translateY(8px); }
  to { opacity: 1; transform: none; }
}

/* Server box */
.server-box {
  position: relative;
  background: var(--ink-850);
  border: 1px solid var(--surface-border);
  box-shadow: inset 4px 0 0 var(--signal);
}

.server-head {
  display: flex;
  align-items: stretch;
  border-bottom: 1px solid var(--surface-border);
}

.server-tab {
  display: inline-flex;
  align-items: center;
  padding: 0 0.8rem 0 1.1rem;
  color: var(--signal);
}

.server-name {
  display: flex;
  align-items: center;
  font-family: var(--font-display);
  font-size: 1.5rem;
  font-weight: 800;
  text-transform: uppercase;
  padding: 0.65rem 0;
}

.server-ver {
  margin-left: auto;
  display: flex;
  align-items: center;
  padding: 0 1rem;
  font-size: 0.8rem;
  font-weight: 600;
  color: var(--ink-900);
  background: var(--chalk);
}

.server-body {
  padding: 1.25rem 1.25rem 1.35rem 1.4rem;
  display: flex;
  flex-direction: column;
  gap: 0.6rem;
}

.server-label {
  font-size: 0.8rem;
  color: var(--text-muted);
}

.ip-code {
  font-size: 0.86rem;
  color: var(--chalk);
  background: var(--ink-950);
  padding: 0.7rem 0.8rem;
  border: 1px solid var(--surface-border);
  word-break: break-all;
}

.btn-copy {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 0.5rem;
  min-height: 44px;
  font-size: 0.9rem;
  font-weight: 600;
  color: var(--chalk);
  box-shadow: inset 0 0 0 1px var(--ink-500);
  transition: box-shadow 0.2s ease, color 0.2s ease;
}

.btn-copy:hover {
  box-shadow: inset 0 0 0 1px var(--chalk-dim), inset 4px 0 0 var(--signal);
}

.btn-copy.done {
  color: var(--success);
  box-shadow: inset 0 0 0 1px var(--success);
}

.server-note {
  font-size: 0.82rem;
  line-height: 1.5;
  color: var(--text-muted);
}

/* ---------- SECTIONS ---------- */
.section {
  padding: clamp(3.5rem, 8vw, 6rem) 0;
}

.section-head {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 0.75rem 2rem;
  margin-bottom: 2rem;
}

.section-title {
  font-size: clamp(2.4rem, 5.5vw, 3.8rem);
  font-weight: 900;
  text-transform: uppercase;
  color: var(--chalk);
}

.section-sub {
  max-width: 42ch;
  color: var(--text-secondary);
  font-size: 0.98rem;
}

/* Roster: broadcast standings list, not a card grid */
.roster {
  list-style: none;
  border-top: 1px solid var(--surface-border);
}

.roster-row {
  position: relative;
  display: grid;
  grid-template-columns: 56px 290px minmax(0, 1fr) 250px;
  align-items: center;
  gap: 1.5rem;
  padding: 1.15rem 1rem 1.15rem 1.25rem;
  border-bottom: 1px solid var(--surface-border);
  transition: background 0.25s ease;
}

.roster-row::before {
  content: "";
  position: absolute;
  left: 0;
  top: 0;
  bottom: 0;
  width: 4px;
  background: var(--signal);
  transform: scaleY(0);
  transform-origin: top;
  transition: transform 0.3s var(--ease-wipe);
}

.roster-row.featured::before,
.roster-row:hover::before {
  transform: scaleY(1);
}

.roster-row:hover {
  background: var(--ink-850);
}

.roster-logo {
  display: flex;
}

.mc-icon-box {
  width: 44px;
  height: 44px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  background: #12301e;
  color: var(--success);
}

.roster-name {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
  transition: transform 0.3s var(--ease-out);
}

.roster-row:hover .roster-name {
  transform: translateX(6px);
}

.roster-name h3 {
  font-family: var(--font-display);
  font-size: 1.9rem;
  font-weight: 800;
  line-height: 0.95;
  text-transform: uppercase;
  color: var(--chalk);
}

.roster-tier {
  font-size: 0.78rem;
  font-weight: 600;
  color: var(--text-muted);
}

.featured .roster-tier {
  color: var(--signal-hot);
}

.roster-desc {
  font-size: 0.95rem;
  line-height: 1.55;
  color: var(--text-secondary);
  max-width: 52ch;
}

.roster-meta {
  display: flex;
  gap: 0.4rem;
  justify-content: flex-end;
  flex-wrap: wrap;
}

.roster-meta span {
  font-size: 0.78rem;
  font-weight: 500;
  white-space: nowrap;
  padding: 0.3rem 0.6rem;
  color: var(--chalk-dim);
  background: var(--ink-800);
}

/* Steps timeline */
.steps-section {
  background: var(--ink-950);
  border-top: 1px solid var(--surface-border);
  border-bottom: 1px solid var(--surface-border);
}

.steps {
  list-style: none;
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
}

.step {
  position: relative;
  padding: 0 1.5rem 0 0;
}

.step::before {
  content: "";
  position: absolute;
  top: 2.2rem;
  left: 3.4rem;
  right: 1rem;
  height: 1px;
  background: var(--ink-600);
}

.step:last-child::before {
  display: none;
}

.step-num {
  display: block;
  font-family: var(--font-display);
  font-size: 4.6rem;
  font-weight: 900;
  line-height: 0.9;
  color: transparent;
  -webkit-text-stroke: 1.5px var(--chalk-dim);
  margin-bottom: 1.25rem;
}

.step:last-child .step-num {
  color: var(--signal);
  -webkit-text-stroke: 0;
}

.step-title {
  font-size: 1.12rem;
  font-weight: 600;
  color: var(--chalk);
  margin-bottom: 0.5rem;
}

.step-desc {
  font-size: 0.93rem;
  line-height: 1.6;
  color: var(--text-secondary);
}

.step-desc code {
  font-size: 0.82rem;
  color: var(--chalk);
  background: var(--ink-800);
  padding: 0.1rem 0.35rem;
}

/* CTA band */
.cta-band {
  background: var(--signal);
  color: #fff;
  padding: clamp(2.75rem, 6vw, 4rem) 0;
}

.cta-inner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 1.75rem 2rem;
}

.cta-title {
  font-size: clamp(2.4rem, 5.5vw, 4rem);
  font-weight: 900;
  text-transform: uppercase;
  line-height: 0.9;
}

.cta-desc {
  margin-top: 0.75rem;
  max-width: 52ch;
  font-size: 1rem;
  color: rgba(255, 255, 255, 0.9);
}

.cta-buttons {
  display: flex;
  flex-wrap: wrap;
  gap: 0.75rem;
}

.cta-primary {
  background-image: linear-gradient(90deg, var(--ink-900) 0 50%, var(--chalk) 50% 100%);
}

.btn-ghost-light {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 0.55rem;
  min-height: 46px;
  padding: 0 1.25rem;
  font-weight: 600;
  font-size: 0.95rem;
  color: #fff;
  box-shadow: inset 0 0 0 1.5px rgba(255, 255, 255, 0.7);
  transition: box-shadow 0.2s ease, background 0.2s ease;
}

.btn-ghost-light:hover {
  background: rgba(0, 0, 0, 0.12);
  box-shadow: inset 0 0 0 1.5px #fff;
}

/* ---------- RESPONSIVE ---------- */
@media (max-width: 1080px) {
  .hero-grid {
    grid-template-columns: 1fr;
    gap: 2.5rem;
  }

  .server-box {
    max-width: 460px;
  }

  .roster-row {
    grid-template-columns: 52px minmax(0, 1fr) auto;
  }

  .roster-desc {
    grid-column: 2 / -1;
  }

  .roster-meta {
    grid-column: 3;
    grid-row: 1;
  }

  .steps {
    grid-template-columns: repeat(2, minmax(0, 1fr));
    row-gap: 2.5rem;
  }

  .step:nth-child(2)::before {
    display: none;
  }
}

@media (max-width: 640px) {
  .hero-arcs {
    width: 120vw;
    right: -62vw;
    top: 24%;
  }

  .hero-title {
    font-size: clamp(3.6rem, 21vw, 5.5rem);
  }

  .hero-plate {
    width: 100%;
  }

  .hero-cta-group .btn-signal,
  .hero-cta-group .btn-line {
    flex: 1 1 100%;
  }

  .roster-row {
    grid-template-columns: 44px minmax(0, 1fr);
    gap: 0.5rem 1rem;
    padding: 1rem 0.25rem 1rem 1rem;
  }

  .roster-name h3 {
    font-size: 1.6rem;
  }

  .roster-desc,
  .roster-meta {
    grid-column: 2;
    grid-row: auto;
    justify-content: flex-start;
  }

  .steps {
    grid-template-columns: 1fr;
    row-gap: 0;
  }

  .step {
    display: grid;
    grid-template-columns: 3.25rem 1fr;
    column-gap: 1rem;
    padding: 0 0 1.75rem;
  }

  .step::before,
  .step:nth-child(2)::before {
    display: block;
    top: 3.9rem;
    bottom: 0.4rem;
    left: 1.1rem;
    right: auto;
    width: 1px;
    height: auto;
  }

  .step:last-child::before {
    display: none;
  }

  .step-num {
    grid-row: span 2;
    font-size: 3.6rem;
    margin: 0;
  }

  .cta-buttons > * {
    flex: 1 1 100%;
  }
}
</style>
