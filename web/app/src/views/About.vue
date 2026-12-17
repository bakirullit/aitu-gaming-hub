<template>
  <div class="about-page">
    <Navbar />

    <section class="about-hero">
      <div class="hero-arcs"><SignalArcs /></div>
      <div class="wrap">
        <p class="section-kicker">Студенческая организация Astana IT University</p>
        <h1 class="hero-title">О клубе</h1>
        <p class="hero-sub">
          Объединяем игроков, организаторов турниров, комментаторов и разработчиков.
          Делаем соревнования в кампусе регулярными, честными и бесплатными для студентов.
        </p>
      </div>
    </section>

    <!-- PILLARS -->
    <section class="section">
      <div class="wrap pillars">
        <article class="pillar">
          <Target :size="22" class="pillar-icon" />
          <h3 class="pillar-title">Соревнования в кампусе</h3>
          <p class="pillar-text">
            Регулярные LAN и онлайн-турниры для студентов AITU: от еженедельных спаррингов до университетских кубков и отборов в сборные.
          </p>
        </article>
        <article class="pillar">
          <Zap :size="22" class="pillar-icon" />
          <h3 class="pillar-title">Лиги и LAN-финалы</h3>
          <p class="pillar-text">
            Факультетские кубки, открытые студенческие серии, консольные турниры в атриуме и трансляции плей-офф.
          </p>
        </article>
        <article class="pillar">
          <Cpu :size="22" class="pillar-icon" />
          <h3 class="pillar-title">Своя платформа</h3>
          <p class="pillar-text">
            Telegram-бот с проверкой штрихкодов и почты @astanait.edu.kz, привязка Steam, админ-консоль и сервер Minecraft SMP.
          </p>
        </article>
      </div>
    </section>

    <!-- DEPARTMENTS -->
    <section class="section dept-section">
      <div class="wrap">
        <div class="section-head">
          <h2 class="section-title">Команда клуба</h2>
          <p class="section-sub">Шесть отделов. В каждый можно попасть через набор в начале семестра.</p>
        </div>

        <div class="dept-grid">
          <article v-for="d in departments" :key="d.name" class="dept-card">
            <span class="dept-icon-box"><component :is="d.icon" :size="20" /></span>
            <div class="dept-body">
              <h3 class="dept-name">{{ d.name }}</h3>
              <span class="dept-tag">{{ d.tag }}</span>
              <p class="dept-desc">{{ d.desc }}</p>
            </div>
          </article>
        </div>
      </div>
    </section>

    <!-- FAQ -->
    <section class="section">
      <div class="wrap faq-wrap">
        <div class="faq-aside">
          <h2 class="section-title">Частые вопросы</h2>
          <p class="section-sub">Не нашли ответ? Напишите в поддержку через бота, раздел «Помощь».</p>
        </div>

        <div class="faq-list">
          <div
            v-for="(item, idx) in faqs"
            :key="idx"
            class="faq-item"
            :class="{ open: openFaq === idx }"
          >
            <button class="faq-question" :aria-expanded="openFaq === idx" @click="toggleFaq(idx)">
              <span>{{ item.q }}</span>
              <ChevronDown :size="20" class="faq-chevron" />
            </button>
            <div v-show="openFaq === idx" class="faq-answer">
              <p>{{ item.a }}</p>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- CONTACTS -->
    <section class="section contacts-section">
      <div class="wrap contacts-grid">
        <div class="contacts-info">
          <h2 class="section-title">Кампус и контакты</h2>

          <ul class="contact-details">
            <li class="contact-row">
              <span class="contact-icon-box"><MapPin :size="18" /></span>
              <div>
                <div class="contact-head">Адрес кампуса</div>
                <div class="contact-val">Астана, пр. Мангилик Ел, С1 (EXPO, блок AITU)</div>
              </div>
            </li>
            <li class="contact-row">
              <span class="contact-icon-box"><Mail :size="18" /></span>
              <div>
                <div class="contact-head">Почта клуба</div>
                <div class="contact-val">
                  <a href="mailto:aitu.gaming.hub@gmail.com">aitu.gaming.hub@gmail.com</a>
                </div>
              </div>
            </li>
            <li class="contact-row">
              <span class="contact-icon-box"><Send :size="18" /></span>
              <div>
                <div class="contact-head">Telegram-бот</div>
                <div class="contact-val">
                  <a href="https://t.me/aitu_gaming_bot" target="_blank" rel="noopener noreferrer">@aitu_gaming_bot</a>
                </div>
              </div>
            </li>
          </ul>
        </div>

        <div class="join-banner">
          <div class="join-head">
            <span class="join-tab"><i class="pixel-heart"></i></span>
            <h4>Хотите в команду клуба?</h4>
          </div>
          <p>
            В начале каждого семестра открываем набор судей, дизайнеров, комментаторов и разработчиков.
          </p>
          <a href="https://t.me/aitu_gaming_bot" target="_blank" rel="noopener noreferrer" class="btn-signal join-btn">
            <Send :size="16" />
            <span>Подать заявку в боте</span>
          </a>
        </div>
      </div>
    </section>

    <Footer />
  </div>
</template>

<script setup>
import { ref } from 'vue'
import {
  Target,
  Zap,
  Cpu,
  Crown,
  Trophy,
  Palette,
  Mic,
  Terminal,
  LifeBuoy,
  ChevronDown,
  MapPin,
  Mail,
  Send,
} from 'lucide-vue-next'
import Navbar from '../components/Navbar.vue'
import Footer from '../components/Footer.vue'
import SignalArcs from '../components/SignalArcs.vue'

const openFaq = ref(0)

const departments = [
  { icon: Crown, name: 'Руководство', tag: 'Executive board', desc: 'Президент, вице-президент и Head Admin: стратегия клуба, работа со Студенческим советом, деканатом и партнёрами.' },
  { icon: Trophy, name: 'Турнирный отдел', tag: 'Tournament ops', desc: 'Кураторы CS2, Dota 2, Valorant, MLBB и FC24. Сетки, регламенты, судейство и подтверждение результатов.' },
  { icon: Palette, name: 'Медиа и SMM', tag: 'Creative team', desc: 'Дизайнеры, фотографы и редакторы: анонсы турниров, графика трансляций, хайлайты и соцсети.' },
  { icon: Mic, name: 'Студия вещания', tag: 'Broadcast и talent', desc: 'Комментаторы, аналитики и обсерверы. Прямые эфиры на Twitch и YouTube со студийными оверлеями.' },
  { icon: Terminal, name: 'Инженерный отдел', tag: 'Dev и tech ops', desc: 'Telegram-бот (Python, aiogram), веб-платформа (FastAPI и Vue 3) и администрирование игровых серверов.' },
  { icon: LifeBuoy, name: 'Комьюнити и поддержка', tag: 'Community desk', desc: 'Модераторы чатов и дежурные Helpdesk: решают вопросы участников во время регистраций и матчей.' },
]

const toggleFaq = (idx) => {
  openFaq.value = openFaq.value === idx ? -1 : idx
}

const faqs = [
  {
    q: 'Кто может участвовать в турнирах AITU Gaming?',
    a: 'Большинство студенческих лиг ориентированы на студентов Astana IT University (бакалавриат и магистратура). Для открытых серий допускаются команды из других вузов и любительские составы.'
  },
  {
    q: 'Как пройти студенческую верификацию?',
    a: 'В Telegram-боте @aitu_gaming_bot выберите раздел «Студенческая верификация», введите свой 6-значный штрихкод AITU и подтвердите одноразовый код с корпоративной почты @astanait.edu.kz.'
  },
  {
    q: 'Платное ли участие в турнирах клуба?',
    a: 'Нет. Участие во всех официальных университетских соревнованиях и студенческих лигах бесплатное.'
  },
  {
    q: 'Как попасть в сборную AITU по киберспорту?',
    a: 'Сборные по CS2, Dota 2, Valorant и MLBB формируются по итогам открытых университетских отборочных и внутренних ладдеров.'
  },
  {
    q: 'Как подключиться к серверу Minecraft?',
    a: 'Получите одноразовый код в @aitu_gaming_bot (раздел Minecraft) и введите его при входе на mc.aitu-gaming.y-not-devs.com, либо подайте заявку в Whitelist через бота.'
  }
]
</script>

<style scoped>
.about-page {
  min-height: 100%;
  display: flex;
  flex-direction: column;
  background: var(--bg-color);
}

.about-hero {
  position: relative;
  overflow: hidden;
  padding: clamp(3rem, 7vw, 5.5rem) 0 clamp(2.5rem, 6vw, 4.5rem);
  border-bottom: 1px solid var(--surface-border);
}

.hero-arcs {
  position: absolute;
  right: -8%;
  top: -60%;
  width: min(60vw, 700px);
  aspect-ratio: 1;
  color: var(--ink-800);
  pointer-events: none;
}

.about-hero .wrap {
  position: relative;
}

.hero-title {
  margin: 1.1rem 0 1.25rem;
  font-size: clamp(4rem, 12vw, 9rem);
  font-weight: 900;
  line-height: 0.82;
  text-transform: uppercase;
  color: var(--chalk);
  animation: rise-in 0.8s var(--ease-out) both;
}

@keyframes rise-in {
  from { opacity: 0; transform: translateY(24px); }
  to { opacity: 1; transform: none; }
}

.hero-sub {
  max-width: 60ch;
  font-size: 1.06rem;
  line-height: 1.65;
  color: var(--text-secondary);
}

.section {
  padding: clamp(3rem, 7vw, 5rem) 0;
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
  font-size: clamp(2.4rem, 5.5vw, 3.6rem);
  font-weight: 900;
  text-transform: uppercase;
  color: var(--chalk);
}

.section-sub {
  max-width: 44ch;
  font-size: 0.98rem;
  color: var(--text-secondary);
}

/* Pillars: three columns separated by rules */
.pillars {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
}

.pillar {
  padding: 0.25rem 2rem 0.5rem;
  border-left: 1px solid var(--surface-border);
}

.pillar:first-child {
  padding-left: 0;
  border-left: 0;
}

.pillar-icon {
  color: var(--signal);
  margin-bottom: 1rem;
}

.pillar-title {
  font-family: var(--font-display);
  font-size: 2rem;
  font-weight: 800;
  line-height: 0.95;
  text-transform: uppercase;
  color: var(--chalk);
  margin-bottom: 0.75rem;
}

.pillar-text {
  font-size: 0.95rem;
  line-height: 1.65;
  color: var(--text-secondary);
}

/* Departments */
.dept-section {
  background: var(--ink-950);
  border-top: 1px solid var(--surface-border);
  border-bottom: 1px solid var(--surface-border);
}

.dept-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  border-top: 1px solid var(--surface-border);
}

.dept-card {
  position: relative;
  display: flex;
  gap: 1.1rem;
  padding: 1.5rem 1.5rem 1.5rem 0;
  border-bottom: 1px solid var(--surface-border);
}

.dept-card:nth-child(odd) {
  border-right: 1px solid var(--surface-border);
}

.dept-card:nth-child(even) {
  padding-left: 1.5rem;
}

.dept-icon-box {
  flex-shrink: 0;
  width: 44px;
  height: 44px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  color: var(--chalk);
  background: var(--ink-800);
  transition: background 0.25s ease, color 0.25s ease;
}

.dept-card:hover .dept-icon-box {
  background: var(--signal);
  color: #fff;
}

.dept-name {
  font-family: var(--font-display);
  font-size: 1.65rem;
  font-weight: 800;
  line-height: 0.95;
  text-transform: uppercase;
  color: var(--chalk);
}

.dept-tag {
  display: block;
  margin: 0.35rem 0 0.6rem;
  font-size: 0.8rem;
  font-weight: 600;
  color: var(--text-muted);
}

.dept-desc {
  font-size: 0.93rem;
  line-height: 1.6;
  color: var(--text-secondary);
}

/* FAQ */
.faq-wrap {
  display: grid;
  grid-template-columns: minmax(0, 0.8fr) minmax(0, 1.4fr);
  gap: 3rem;
  align-items: start;
}

.faq-aside .section-sub {
  margin-top: 1rem;
}

.faq-list {
  border-top: 1px solid var(--surface-border);
}

.faq-item {
  position: relative;
  border-bottom: 1px solid var(--surface-border);
}

.faq-item::before {
  content: "";
  position: absolute;
  left: 0;
  top: 0;
  bottom: 0;
  width: 3px;
  background: var(--signal);
  transform: scaleY(0);
  transform-origin: top;
  transition: transform 0.3s var(--ease-wipe);
}

.faq-item.open::before {
  transform: scaleY(1);
}

.faq-question {
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  padding: 1.15rem 0.25rem 1.15rem 1.1rem;
  font-size: 1.02rem;
  font-weight: 600;
  text-align: left;
  color: var(--chalk);
}

.faq-question:hover {
  background: var(--ink-850);
}

.faq-chevron {
  flex-shrink: 0;
  color: var(--text-muted);
  transition: transform 0.3s var(--ease-out), color 0.2s ease;
}

.faq-item.open .faq-chevron {
  transform: rotate(180deg);
  color: var(--signal);
}

.faq-answer {
  padding: 0 1rem 1.25rem 1.1rem;
}

.faq-answer p {
  max-width: 64ch;
  font-size: 0.95rem;
  line-height: 1.65;
  color: var(--text-secondary);
}

/* Contacts */
.contacts-section {
  border-top: 1px solid var(--surface-border);
}

.contacts-grid {
  display: grid;
  grid-template-columns: minmax(0, 1.2fr) minmax(0, 1fr);
  gap: 3rem;
  align-items: start;
}

.contact-details {
  list-style: none;
  margin-top: 1.75rem;
  display: flex;
  flex-direction: column;
  gap: 1.25rem;
}

.contact-row {
  display: flex;
  gap: 1rem;
  align-items: flex-start;
}

.contact-icon-box {
  flex-shrink: 0;
  width: 42px;
  height: 42px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  color: var(--signal);
  background: var(--ink-850);
  border: 1px solid var(--surface-border);
}

.contact-head {
  font-size: 0.82rem;
  color: var(--text-muted);
  margin-bottom: 0.15rem;
}

.contact-val {
  font-size: 1rem;
  font-weight: 500;
  color: var(--chalk);
  word-break: break-word;
}

.contact-val a:hover {
  text-decoration: underline;
  text-decoration-color: var(--signal);
  text-underline-offset: 3px;
}

.join-banner {
  background: var(--chalk);
  color: var(--ink-900);
  padding-bottom: 1.5rem;
}

.join-head {
  display: flex;
  align-items: stretch;
  margin-bottom: 1rem;
}

.join-tab {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 52px;
  background: var(--signal);
}

.join-tab .pixel-heart {
  --heart: #fff;
  transform: scale(1.7);
}

.join-head h4 {
  padding: 1rem 1.25rem 0.85rem;
  font-family: var(--font-display);
  font-size: 2rem;
  font-weight: 900;
  line-height: 0.95;
  text-transform: uppercase;
}

.join-banner p {
  padding: 0 1.5rem;
  font-size: 0.95rem;
  line-height: 1.6;
  color: #3A4562;
  margin-bottom: 1.25rem;
}

.join-btn {
  margin-left: 1.5rem;
  background-image: linear-gradient(90deg, var(--ink-900) 0 50%, var(--signal) 50% 100%);
}

.join-btn:hover {
  color: #fff;
}

@media (max-width: 900px) {
  .pillars {
    grid-template-columns: 1fr;
    gap: 2rem;
  }

  .pillar {
    padding: 0 0 0 1.25rem;
    border-left: 1px solid var(--surface-border);
  }

  .pillar:first-child {
    padding-left: 1.25rem;
    border-left: 1px solid var(--surface-border);
  }

  .dept-grid {
    grid-template-columns: 1fr;
  }

  .dept-card,
  .dept-card:nth-child(even) {
    padding: 1.25rem 0;
    border-right: 0;
  }

  .dept-card:nth-child(odd) {
    border-right: 0;
  }

  .faq-wrap,
  .contacts-grid {
    grid-template-columns: 1fr;
    gap: 2rem;
  }
}
</style>
