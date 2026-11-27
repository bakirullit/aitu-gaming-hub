<template>
  <div class="about-page">
    <Navbar />

    <!-- HERO SECTION -->
    <section class="about-hero">
      <div class="hero-container">
        <div class="section-kicker">AITU ESPORTS ORGANIZATION</div>
        <h1 class="hero-title">О клубе AITU Gaming Hub</h1>
        <p class="hero-sub">
          Студенческая организация Astana IT University. Объединяем игроков, организаторов турниров, комментаторов и разработчиков.
        </p>
      </div>
    </section>

    <!-- STRUCTURE & INFRASTRUCTURE -->
    <section class="section">
      <div class="section-container">
        <div class="overview-bento">
          <div class="overview-card">
            <div class="overview-head">
              <Target :size="18" class="accent-icon" />
              <span class="overview-kicker">ЦЕЛЬ КЛУБА</span>
            </div>
            <h3 class="overview-title">Соревновательная среда в кампусе</h3>
            <p class="overview-text">
              Регулярные LAN и онлайн-турниры для студентов AITU: от еженедельных спаррингов до университетских кубков и отборов в сборные команды.
            </p>
          </div>

          <div class="overview-card">
            <div class="overview-head">
              <Zap :size="18" class="accent-icon" />
              <span class="overview-kicker">ФОРМАТЫ</span>
            </div>
            <h3 class="overview-title">Лиги и LAN-финалы</h3>
            <p class="overview-text">
              Факультетские кубки, открытая воскресная серия AITU Open Sunday, консольные турниры в атриуме и трансляции плей-офф.
            </p>
          </div>

          <div class="overview-card">
            <div class="overview-head">
              <Cpu :size="18" class="accent-icon" />
              <span class="overview-kicker">ИНФРАСТРУКТУРА</span>
            </div>
            <h3 class="overview-title">Собственная платформа</h3>
            <p class="overview-text">
              Telegram-бот с проверкой штрихкодов AITU и почты @astanait.edu.kz, Steam OpenID привязка, админ-консоль и сервер Minecraft SMP.
            </p>
          </div>
        </div>
      </div>
    </section>

    <!-- DEPARTMENTS -->
    <section class="section departments-section">
      <div class="section-container">
        <div class="section-header">
          <div class="section-kicker">СТРУКТУРА ОРГАНИЗАЦИИ</div>
          <h2 class="section-title">Комитеты и отделы</h2>
        </div>

        <div class="dept-grid">
          <div class="dept-card">
            <div class="dept-header">
              <div class="dept-icon-box"><Crown :size="18" /></div>
              <div>
                <h3 class="dept-name">Руководство и координация</h3>
                <span class="dept-tag">EXECUTIVE BOARD</span>
              </div>
            </div>
            <p class="dept-desc">
              Президент, вице-президент и Head Admin: стратегия клуба, взаимодействие со Студенческим советом, деканатом и партнёрами.
            </p>
          </div>

          <div class="dept-card">
            <div class="dept-header">
              <div class="dept-icon-box"><Trophy :size="18" /></div>
              <div>
                <h3 class="dept-name">Турнирный отдел</h3>
                <span class="dept-tag">TOURNAMENT OPS</span>
              </div>
            </div>
            <p class="dept-desc">
              Кураторы CS2, Dota 2, Valorant, MLBB и FC24. Сетки, регламенты, судейство и подтверждение результатов матчей.
            </p>
          </div>

          <div class="dept-card">
            <div class="dept-header">
              <div class="dept-icon-box"><Palette :size="18" /></div>
              <div>
                <h3 class="dept-name">Медиа и SMM</h3>
                <span class="dept-tag">CREATIVE TEAM</span>
              </div>
            </div>
            <p class="dept-desc">
              Дизайнеры, фотографы и редакторы: анонсы турниров, графика трансляций, хайлайты и ведение социальных сетей.
            </p>
          </div>

          <div class="dept-card">
            <div class="dept-header">
              <div class="dept-icon-box"><Mic :size="18" /></div>
              <div>
                <h3 class="dept-name">Студия вещания</h3>
                <span class="dept-tag">BROADCAST & TALENT</span>
              </div>
            </div>
            <p class="dept-desc">
              Комментаторы, аналитики и обсерверы. Продакшн прямых эфиров на Twitch и YouTube со студийными оверлеями.
            </p>
          </div>

          <div class="dept-card">
            <div class="dept-header">
              <div class="dept-icon-box"><Terminal :size="18" /></div>
              <div>
                <h3 class="dept-name">Инженерный отдел</h3>
                <span class="dept-tag">DEV & TECH OPS</span>
              </div>
            </div>
            <p class="dept-desc">
              Разработка Telegram-бота (Python/aiogram), веб-платформы (FastAPI + Vue 3) и администрирование игровых серверов.
            </p>
          </div>

          <div class="dept-card">
            <div class="dept-header">
              <div class="dept-icon-box"><LifeBuoy :size="18" /></div>
              <div>
                <h3 class="dept-name">Комьюнити и саппорт</h3>
                <span class="dept-tag">COMMUNITY DESK</span>
              </div>
            </div>
            <p class="dept-desc">
              Модераторы чатов и дежурные тикет-системы Helpdesk, решающие вопросы участников во время регистраций и матчей.
            </p>
          </div>
        </div>
      </div>
    </section>

    <!-- FAQ -->
    <section class="section">
      <div class="section-container">
        <div class="section-header">
          <div class="section-kicker">FAQ</div>
          <h2 class="section-title">Частые вопросы</h2>
        </div>

        <div class="faq-list">
          <div
            v-for="(item, idx) in faqs"
            :key="idx"
            class="faq-item"
            :class="{ open: openFaq === idx }"
            @click="toggleFaq(idx)"
          >
            <div class="faq-question">
              <span>{{ item.q }}</span>
              <ChevronDown :size="18" class="faq-chevron" />
            </div>
            <div v-show="openFaq === idx" class="faq-answer">
              <p>{{ item.a }}</p>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- CONTACTS & CAMPUS -->
    <section class="section contacts-section">
      <div class="section-container">
        <div class="contacts-card">
          <div class="contacts-info">
            <div class="section-kicker">ЛОКАЦИЯ И СВЯЗЬ</div>
            <h3 class="contacts-title">Кампус и контакты</h3>

            <div class="contact-details">
              <div class="contact-row">
                <div class="contact-icon-box"><MapPin :size="16" /></div>
                <div>
                  <div class="contact-head">Адрес кампуса</div>
                  <div class="contact-val">г. Астана, пр. Мангилик Ел, С1 (EXPO, блок AITU)</div>
                </div>
              </div>

              <div class="contact-row">
                <div class="contact-icon-box"><Mail :size="16" /></div>
                <div>
                  <div class="contact-head">Официальный Email</div>
                  <div class="contact-val">
                    <a href="mailto:aitu.gaming.hub@gmail.com">aitu.gaming.hub@gmail.com</a>
                  </div>
                </div>
              </div>

              <div class="contact-row">
                <div class="contact-icon-box"><Send :size="16" /></div>
                <div>
                  <div class="contact-head">Telegram-бот</div>
                  <div class="contact-val">
                    <a href="https://t.me/aitu_gaming_bot" target="_blank" rel="noopener noreferrer">@aitu_gaming_bot</a>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <div class="join-banner">
            <div class="section-kicker">НАБОР В КОМАНДУ</div>
            <h4>Хочешь стать частью Staff?</h4>
            <p>
              В начале каждого семестра мы открываем набор судей, дизайнеров, комментаторов и разработчиков.
            </p>
            <a href="https://t.me/aitu_gaming_bot" target="_blank" rel="noopener noreferrer" class="btn-join-staff">
              <Send :size="15" />
              <span>Подать заявку в боте</span>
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

const openFaq = ref(0)

const toggleFaq = (idx) => {
  openFaq.value = openFaq.value === idx ? -1 : idx
}

const faqs = [
  {
    q: 'Кто может участвовать в турнирах AITU Gaming Hub?',
    a: 'Большинство студенческих лиг ориентированы на студентов Astana IT University (бакалавриат и магистратура). Для открытых серий (например, AITU Open Sunday) допускаются команды из других вузов и любительские составы.'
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
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  background-color: var(--bg-color);
  color: var(--text-primary);
}

.about-hero {
  padding: 56px 24px 44px;
  background: var(--surface-bg);
  border-bottom: 1px solid var(--surface-border);
}

.hero-container,
.section-container {
  max-width: 1280px;
  margin: 0 auto;
}

.hero-title {
  font-size: clamp(26px, 3.6vw, 40px);
  font-weight: 800;
  margin: 10px 0 14px;
}

.hero-sub {
  font-size: 15px;
  color: var(--text-secondary);
  max-width: 680px;
  line-height: 1.6;
}

.section {
  padding: 48px 24px;
}

.departments-section,
.contacts-section {
  background: var(--surface-bg);
  border-top: 1px solid var(--surface-border);
  border-bottom: 1px solid var(--surface-border);
}

.section-header {
  margin-bottom: 24px;
}

.section-title {
  font-size: 22px;
  font-weight: 700;
  margin-top: 6px;
}

.overview-bento {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 14px;
}

.overview-card {
  background: var(--surface-bg);
  border: 1px solid var(--surface-border);
  border-radius: var(--radius-md);
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.overview-head {
  display: flex;
  align-items: center;
  gap: 8px;
}

.accent-icon {
  color: var(--accent);
}

.overview-kicker {
  font-family: var(--font-mono);
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.08em;
  color: var(--text-muted);
}

.overview-title {
  font-size: 16px;
  font-weight: 700;
}

.overview-text {
  font-size: 13.5px;
  color: var(--text-secondary);
  line-height: 1.55;
}

.dept-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 14px;
}

.dept-card {
  background: var(--bg-color);
  border: 1px solid var(--surface-border);
  border-radius: var(--radius-md);
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 12px;
  transition: border-color 150ms ease;
}

.dept-card:hover {
  border-color: var(--accent-border);
}

.dept-header {
  display: flex;
  align-items: center;
  gap: 12px;
}

.dept-icon-box {
  width: 36px;
  height: 36px;
  border-radius: var(--radius-sm);
  background: var(--accent-subtle);
  border: 1px solid var(--accent-border);
  color: var(--accent);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.dept-name {
  font-size: 15px;
  font-weight: 700;
}

.dept-tag {
  font-family: var(--font-mono);
  font-size: 10px;
  font-weight: 600;
  color: var(--text-muted);
  letter-spacing: 0.08em;
}

.dept-desc {
  font-size: 13px;
  color: var(--text-secondary);
  line-height: 1.55;
}

.faq-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
  max-width: 900px;
}

.faq-item {
  background: var(--surface-bg);
  border: 1px solid var(--surface-border);
  border-radius: var(--radius-md);
  padding: 16px 20px;
  cursor: pointer;
  transition: border-color 150ms ease;
}

.faq-item.open {
  border-color: var(--accent-border);
}

.faq-question {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  font-size: 14.5px;
  font-weight: 600;
}

.faq-chevron {
  color: var(--text-muted);
  flex-shrink: 0;
  transition: transform 150ms ease;
}

.faq-item.open .faq-chevron {
  transform: rotate(180deg);
  color: var(--accent);
}

.faq-answer {
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px solid var(--surface-border);
  font-size: 13.5px;
  color: var(--text-secondary);
  line-height: 1.6;
}

.contacts-card {
  display: grid;
  grid-template-columns: 1.3fr 1fr;
  gap: 24px;
  background: var(--bg-color);
  border: 1px solid var(--surface-border);
  border-radius: var(--radius-md);
  padding: 28px;
}

.contacts-title {
  font-size: 20px;
  font-weight: 700;
  margin: 6px 0 18px;
}

.contact-details {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.contact-row {
  display: flex;
  align-items: center;
  gap: 12px;
}

.contact-icon-box {
  width: 34px;
  height: 34px;
  border-radius: var(--radius-sm);
  background: var(--surface-bg);
  border: 1px solid var(--surface-border);
  color: var(--accent);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.contact-head {
  font-family: var(--font-mono);
  font-size: 10px;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: var(--text-muted);
}

.contact-val {
  font-size: 13.5px;
  color: var(--text-primary);
}

.contact-val a {
  color: var(--accent);
}

.join-banner {
  background: var(--surface-bg);
  border: 1px solid var(--surface-border);
  border-left: 3px solid var(--accent);
  border-radius: var(--radius-md);
  padding: 22px;
  display: flex;
  flex-direction: column;
  justify-content: center;
  gap: 10px;
}

.join-banner h4 {
  font-size: 17px;
  font-weight: 700;
}

.join-banner p {
  font-size: 13px;
  color: var(--text-secondary);
  line-height: 1.55;
}

.btn-join-staff {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  margin-top: 6px;
  background: var(--accent);
  color: #ffffff;
  font-size: 13px;
  font-weight: 700;
  padding: 10px 16px;
  border-radius: var(--radius-sm);
  width: fit-content;
  transition: background 150ms ease;
}

.btn-join-staff:hover {
  background: var(--accent-hover);
}

@media (max-width: 960px) {
  .overview-bento,
  .dept-grid,
  .contacts-card {
    grid-template-columns: 1fr;
  }
}
</style>
