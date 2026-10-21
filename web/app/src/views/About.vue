<template>
  <div class="about-page">
    <Navbar />

    <!-- HERO SECTION -->
    <section class="about-hero">
      <div class="about-hero-bg"></div>
      <div class="hero-container">
        <div class="hero-badge">AITU ESPORTS ORGANIZATION</div>
        <h1 class="hero-title">О клубе AITU Gaming Hub</h1>
        <p class="hero-sub">
          Студенческая организация Astana IT University, объединяющая сотни геймеров, киберспортсменов, кастеров и разработчиков.
        </p>
      </div>
    </section>

    <!-- MISSION & VISION -->
    <section class="section mission-section">
      <div class="section-container">
        <div class="mission-grid">
          <div class="mission-card">
            <div class="mission-icon">🎯</div>
            <h3 class="mission-title">Наша миссия</h3>
            <p class="mission-text">
              Создать в стенах Astana IT University комфортную соревновательную среду, где каждый студент может реализовать свой потенциал — как профессиональный игрок, организатор турниров, комментатор или спортивный аналитик.
            </p>
          </div>

          <div class="mission-card">
            <div class="mission-icon">⚡</div>
            <h3 class="mission-title">Экосистема соревнований</h3>
            <p class="mission-text">
              Мы регулярно проводим внутренние факультетские спарринги, открытые воскресные лиги AITU Open, масштабные LAN-финалы в атриуме университета и отборы в сборные команды университета на республиканские первенства.
            </p>
          </div>

          <div class="mission-card">
            <div class="mission-icon">💻</div>
            <h3 class="mission-title">Собственные IT-продукты</h3>
            <p class="mission-text">
              AITU Gaming Hub разрабатывает собственную цифровую инфраструктуру: умного Telegram-бота для автоматической валидации студентов через штрихкоды и корпоративную почту, веб-платформу и выделенные игровые серверы.
            </p>
          </div>
        </div>
      </div>
    </section>

    <!-- STRUCTURE & DEPARTMENTS -->
    <section class="section departments-section">
      <div class="section-container">
        <div class="section-header">
          <div class="section-tag">СТРУКТУРА ОРГАНИЗАЦИИ</div>
          <h2 class="section-title">Как устроен наш клуб</h2>
          <p class="section-subtitle">
            За каждым турниром и трансляцией стоит слаженная команда студенческих комитетов.
          </p>
        </div>

        <div class="dept-grid">
          <!-- Dept 1 -->
          <div class="dept-card">
            <div class="dept-header">
              <span class="dept-icon">👑</span>
              <div>
                <h3 class="dept-name">Руководство & Координация</h3>
                <span class="dept-tag">Executive Board</span>
              </div>
            </div>
            <p class="dept-desc">
              Президент, Вице-президент и Head Admin координируют стратегию развития клуба, взаимодействие со Студенческим советом, Деканатом и внешними спонсорами.
            </p>
          </div>

          <!-- Dept 2 -->
          <div class="dept-card">
            <div class="dept-header">
              <span class="dept-icon">🏆</span>
              <div>
                <h3 class="dept-name">Турнирный отдел</h3>
                <span class="dept-tag">Tournament Ops</span>
              </div>
            </div>
            <p class="dept-desc">
              Кураторы дисциплин CS2, Dota 2, Valorant, MLBB и FC24. Отвечают за сетки, регламенты соревнований, серверную часть, судейство и подтверждение результатов матчей.
            </p>
          </div>

          <!-- Dept 3 -->
          <div class="dept-card">
            <div class="dept-header">
              <span class="dept-icon">🎨</span>
              <div>
                <h3 class="dept-name">Медиа & SMM</h3>
                <span class="dept-tag">Creative Team</span>
              </div>
            </div>
            <p class="dept-desc">
              Дизайнеры, моушн-дизайнеры, фотографы и авторы контента. Создают фирменный стиль клуба, карточки анонсов, хайлайты соревнований и ведут соцсети.
            </p>
          </div>

          <!-- Dept 4 -->
          <div class="dept-card">
            <div class="dept-header">
              <span class="dept-icon">🎙️</span>
              <div>
                <h3 class="dept-name">Студия вещания</h3>
                <span class="dept-tag">Broadcast & Talent</span>
              </div>
            </div>
            <p class="dept-desc">
              Комментаторы, аналитики и обсерверы. Обеспечивают студийный продакшн прямых трансляций матчей на Twitch и YouTube с оверлеями и графикой.
            </p>
          </div>

          <!-- Dept 5 -->
          <div class="dept-card">
            <div class="dept-header">
              <span class="dept-icon">🛠️</span>
              <div>
                <h3 class="dept-name">Инженерный отдел</h3>
                <span class="dept-tag">Dev & Tech Ops</span>
              </div>
            </div>
            <p class="dept-desc">
              Разработчики Telegram-бота на Python/Aiogram, веб-платформы на Vue 3 и FastAPI, а также администраторы серверов Minecraft и CS2 серверов.
            </p>
          </div>

          <!-- Dept 6 -->
          <div class="dept-card">
            <div class="dept-header">
              <span class="dept-icon">🤝</span>
              <div>
                <h3 class="dept-name">Комьюнити & Саппорт</h3>
                <span class="dept-tag">Community Desk</span>
              </div>
            </div>
            <p class="dept-desc">
              Модераторы чатов, координаторы игроков и дежурные тикет-системы Helpdesk, оперативно решающие вопросы участников турниров в режиме 24/7.
            </p>
          </div>
        </div>
      </div>
    </section>

    <!-- FAQ SECTION -->
    <section class="section faq-section">
      <div class="section-container">
        <div class="section-header">
          <div class="section-tag">ЧАСТО ЗАДАВАЕМЫЕ ВОПРОСЫ</div>
          <h2 class="section-title">Вопросы и ответы</h2>
          <p class="section-subtitle">Всё, что нужно знать об участии в жизни клуба.</p>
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
              <svg viewBox="0 0 24 24" width="20" height="20" fill="currentColor" class="faq-chevron">
                <path d="M7.41 8.59L12 13.17l4.59-4.58L18 10l-6 6-6-6 1.41-1.41z"/>
              </svg>
            </div>
            <div v-show="openFaq === idx" class="faq-answer">
              <p>{{ item.a }}</p>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- CONTACTS & CAMPUS LOCATION -->
    <section class="section contacts-section">
      <div class="section-container">
        <div class="contacts-card">
          <div class="contacts-info">
            <h3 class="contacts-title">Наш кампус и локация</h3>
            <p class="contacts-sub">
              Мы базируемся в здании одного из самых технологичных вузов Казахстана — Astana IT University.
            </p>

            <div class="contact-details">
              <div class="contact-row">
                <span class="contact-icon">📍</span>
                <div>
                  <div class="contact-head">Адрес кампуса</div>
                  <div class="contact-val">Казахстан, г. Астана, пр. Мангилик Ел, С1 (Территория EXPO, блок AITU)</div>
                </div>
              </div>

              <div class="contact-row">
                <span class="contact-icon">✉️</span>
                <div>
                  <div class="contact-head">Официальный Email</div>
                  <div class="contact-val">
                    <a href="mailto:aitu.gaming.hub@gmail.com">aitu.gaming.hub@gmail.com</a>
                  </div>
                </div>
              </div>

              <div class="contact-row">
                <span class="contact-icon">🤖</span>
                <div>
                  <div class="contact-head">Telegram-бот поддержки</div>
                  <div class="contact-val">
                    <a href="https://t.me/aitu_gaming_bot" target="_blank">@aitu_gaming_bot</a>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <div class="contacts-side">
            <div class="join-banner">
              <div class="join-tag">ПРИСОЕДИНЯЙСЯ К НАМ</div>
              <h4>Хочешь стать частью Staff?</h4>
              <p>
                Мы открываем набор волонтеров, дизайнеров, судей и разработчиков в начале каждого учебного семестра.
              </p>
              <a href="https://t.me/aitu_gaming_bot" target="_blank" class="btn-join-staff">
                Подать заявку через бота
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

const openFaq = ref(0)

const toggleFaq = (idx) => {
  openFaq.value = openFaq.value === idx ? -1 : idx
}

const faqs = [
  {
    q: 'Кто может участвовать в турнирах AITU Gaming Hub?',
    a: 'Большинство студенческих лиг ориентированы на студентов Astana IT University (бакалавриат и магистратура). При этом мы также проводим серии турниров формата Open (например, AITU Open Sunday), в которых могут принять участие сборные из других университетов и открытые любительские составы.'
  },
  {
    q: 'Как пройти студенческую верификацию?',
    a: 'Верификация проходит в Telegram-боте @aitu_gaming_bot: выберите пункт «Студенческая верификация», введите свой 6-значный штрихкод студента AITU и подтвердите одноразовый 6-значный код безопасности, высланный на ваш корпоративный ящик @astanait.edu.kz.'
  },
  {
    q: 'Платное ли участие в турнирах клуба?',
    a: 'Нет! Участие во всех официальных университетских соревнованиях и студенческих лигах полностью бесплатное благодаря поддержке Astana IT University и спонсоров.'
  },
  {
    q: 'Как попасть в официальную сборную AITU по киберспорту?',
    a: 'Сборные команды университета по CS2, Dota 2, Valorant и MLBB формируются по итогам открытых университетских отборочных и внутренних ладдеров. Лучшие игроки получают приглашение на тренировочные сборы и представляют вуз на республиканских чемпионатах.'
  },
  {
    q: 'Как подключиться к серверу Minecraft?',
    a: 'Для подключения к серверу mc.aitu-gaming.y-not-devs.com необходимо получить код в боте (@aitu_gaming_bot в разделе Minecraft) и ввести его при первом входе, либо подать заявку на добавление ника в Whitelist.'
  }
]
</script>

<style scoped>
.about-page {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  background-color: #0a0d14;
  color: #f8fafc;
}

/* HERO */
.about-hero {
  position: relative;
  overflow: hidden;
  padding: 90px 24px 60px;
  background: radial-gradient(circle at 50% 20%, #1e1428 0%, #0a0d14 70%);
  border-bottom: 1px solid rgba(255, 255, 255, 0.06);
  text-align: center;
}

.about-hero-bg {
  position: absolute;
  top: -100px;
  left: 50%;
  transform: translateX(-50%);
  width: 600px;
  height: 400px;
  background: radial-gradient(circle, rgba(239, 68, 68, 0.25) 0%, transparent 70%);
  filter: blur(80px);
  pointer-events: none;
}

.hero-container {
  max-width: 860px;
  margin: 0 auto;
  position: relative;
  z-index: 10;
}

.hero-badge {
  display: inline-block;
  font-size: 11px;
  font-weight: 800;
  letter-spacing: 1.5px;
  color: #ef4444;
  background: rgba(239, 68, 68, 0.1);
  border: 1px solid rgba(239, 68, 68, 0.3);
  padding: 5px 12px;
  border-radius: 20px;
  margin-bottom: 18px;
}

.hero-title {
  font-size: 46px;
  font-weight: 900;
  letter-spacing: -1px;
  color: #ffffff;
  margin-bottom: 16px;
}

.hero-sub {
  font-size: 17px;
  color: #94a3b8;
  line-height: 1.6;
}

/* SECTIONS */
.section {
  padding: 80px 24px;
}

.section-container {
  max-width: 1280px;
  margin: 0 auto;
}

.section-header {
  text-align: center;
  max-width: 680px;
  margin: 0 auto 50px;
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
  font-size: 34px;
  font-weight: 800;
  color: #ffffff;
  margin-bottom: 12px;
  letter-spacing: -0.5px;
}

.section-subtitle {
  font-size: 15px;
  color: #94a3b8;
  line-height: 1.6;
}

/* MISSION CARDS */
.mission-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
  gap: 24px;
}

.mission-card {
  background: rgba(16, 20, 31, 0.7);
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: 20px;
  padding: 36px 30px;
  transition: all 0.25s;
}

.mission-card:hover {
  transform: translateY(-3px);
  border-color: rgba(239, 68, 68, 0.3);
  box-shadow: 0 15px 35px rgba(0, 0, 0, 0.4);
}

.mission-icon {
  font-size: 36px;
  margin-bottom: 18px;
}

.mission-title {
  font-size: 20px;
  font-weight: 800;
  color: #ffffff;
  margin-bottom: 12px;
}

.mission-text {
  font-size: 14.5px;
  line-height: 1.65;
  color: #94a3b8;
}

/* DEPARTMENTS */
.dept-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(350px, 1fr));
  gap: 24px;
}

.dept-card {
  background: rgba(16, 20, 31, 0.7);
  border: 1px solid rgba(255, 255, 255, 0.07);
  border-radius: 18px;
  padding: 30px;
  transition: all 0.25s;
}

.dept-card:hover {
  transform: translateY(-3px);
  border-color: rgba(255, 255, 255, 0.15);
}

.dept-header {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-bottom: 16px;
}

.dept-icon {
  font-size: 28px;
  width: 48px;
  height: 48px;
  border-radius: 12px;
  background: rgba(255, 255, 255, 0.04);
  display: flex;
  align-items: center;
  justify-content: center;
  border: 1px solid rgba(255, 255, 255, 0.08);
}

.dept-name {
  font-size: 17px;
  font-weight: 800;
  color: #ffffff;
}

.dept-tag {
  font-size: 11px;
  font-weight: 700;
  color: #ef4444;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.dept-desc {
  font-size: 14px;
  line-height: 1.6;
  color: #94a3b8;
}

/* FAQ */
.faq-list {
  max-width: 820px;
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.faq-item {
  background: rgba(16, 20, 31, 0.8);
  border: 1px solid rgba(255, 255, 255, 0.07);
  border-radius: 14px;
  overflow: hidden;
  cursor: pointer;
  transition: all 0.2s;
}

.faq-item:hover {
  border-color: rgba(255, 255, 255, 0.15);
}

.faq-item.open {
  border-color: rgba(239, 68, 68, 0.35);
  background: rgba(18, 23, 36, 0.95);
}

.faq-question {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 20px 24px;
  font-size: 16px;
  font-weight: 700;
  color: #ffffff;
}

.faq-chevron {
  transition: transform 0.25s ease;
  color: #94a3b8;
  flex-shrink: 0;
}

.faq-item.open .faq-chevron {
  transform: rotate(180deg);
  color: #ef4444;
}

.faq-answer {
  padding: 0 24px 20px;
  font-size: 14.5px;
  line-height: 1.65;
  color: #94a3b8;
  border-top: 1px solid rgba(255, 255, 255, 0.04);
  padding-top: 14px;
}

/* CONTACTS */
.contacts-card {
  background: linear-gradient(135deg, rgba(20, 26, 42, 0.9) 0%, rgba(13, 17, 28, 0.95) 100%);
  border: 1px solid rgba(255, 255, 255, 0.09);
  border-radius: 24px;
  padding: 48px;
  display: grid;
  grid-template-columns: 1.4fr 1fr;
  gap: 40px;
}

.contacts-title {
  font-size: 26px;
  font-weight: 800;
  color: #ffffff;
  margin-bottom: 8px;
}

.contacts-sub {
  font-size: 14px;
  color: #94a3b8;
  margin-bottom: 30px;
}

.contact-details {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.contact-row {
  display: flex;
  align-items: flex-start;
  gap: 14px;
}

.contact-icon {
  font-size: 20px;
}

.contact-head {
  font-size: 12px;
  text-transform: uppercase;
  font-weight: 700;
  color: #ef4444;
  margin-bottom: 2px;
}

.contact-val {
  font-size: 14px;
  color: #e2e8f0;
}

.contact-val a {
  color: #38bdf8;
  text-decoration: underline;
}

/* JOIN STAFF CARD */
.join-banner {
  background: rgba(10, 14, 24, 0.7);
  border: 1px dashed rgba(239, 68, 68, 0.35);
  border-radius: 18px;
  padding: 32px;
  text-align: center;
  height: 100%;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  gap: 14px;
}

.join-tag {
  font-size: 10px;
  font-weight: 800;
  letter-spacing: 1px;
  color: #ef4444;
}

.join-banner h4 {
  font-size: 20px;
  font-weight: 800;
  color: #ffffff;
}

.join-banner p {
  font-size: 13.5px;
  color: #94a3b8;
  line-height: 1.55;
}

.btn-join-staff {
  background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
  color: #ffffff;
  padding: 12px 24px;
  border-radius: 10px;
  font-size: 13.5px;
  font-weight: 700;
  text-decoration: none;
  transition: all 0.2s;
  box-shadow: 0 4px 15px rgba(239, 68, 68, 0.3);
}

.btn-join-staff:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(239, 68, 68, 0.45);
}

@media (max-width: 900px) {
  .hero-title {
    font-size: 34px;
  }
  .contacts-card {
    grid-template-columns: 1fr;
    padding: 32px 20px;
  }
}
</style>
