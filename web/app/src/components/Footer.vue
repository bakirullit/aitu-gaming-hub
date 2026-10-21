<template>
  <footer class="public-footer">
    <div class="footer-container">
      <div class="footer-top">
        <!-- Col 1: Brand & Mission -->
        <div class="footer-brand">
          <div class="brand-row">
            <img src="/logo.png" alt="AITU Gaming" class="footer-logo" />
            <div>
              <div class="footer-name">AITU Gaming Hub</div>
              <div class="footer-sub">Astana IT University Esports</div>
            </div>
          </div>
          <p class="footer-desc">
            Официальное киберспортивное сообщество Astana IT University. Проводим университетские лиги, LAN-чемпионаты, развиваем сборные команды и студенческий гейминг.
          </p>
          <div class="location-badge">
            <svg viewBox="0 0 24 24" width="14" height="14" fill="currentColor">
              <path d="M12 2C8.13 2 5 5.13 5 9c0 5.25 7 13 7 13s7-7.75 7-13c0-3.87-3.13-7-7-7zm0 9.5c-1.38 0-2.5-1.12-2.5-2.5s1.12-2.5 2.5-2.5 2.5 1.12 2.5 2.5-1.12 2.5-2.5 2.5z"/>
            </svg>
            <span>г. Астана, пр. Мангилик Ел, С1 (EXPO AITU)</span>
          </div>
        </div>

        <!-- Col 2: Navigation -->
        <div class="footer-col">
          <h4 class="col-title">Навигация</h4>
          <ul class="col-links">
            <li><router-link to="/">Главная страница</router-link></li>
            <li><router-link to="/tournaments">Расписание турниров</router-link></li>
            <li><router-link to="/about">О клубе и руководстве</router-link></li>
            <li><router-link to="/lootbox">Staff Reveal Box</router-link></li>
            <li><router-link to="/login">Авторизация организатора</router-link></li>
          </ul>
        </div>

        <!-- Col 3: Disciplines -->
        <div class="footer-col">
          <h4 class="col-title">Дисциплины</h4>
          <ul class="col-links">
            <li><router-link to="/tournaments">Counter-Strike 2</router-link></li>
            <li><router-link to="/tournaments">Dota 2</router-link></li>
            <li><router-link to="/tournaments">Valorant</router-link></li>
            <li><router-link to="/tournaments">Mobile Legends: Bang Bang</router-link></li>
            <li><router-link to="/tournaments">Minecraft AITU Server</router-link></li>
          </ul>
        </div>

        <!-- Col 4: Community & Bot -->
        <div class="footer-col">
          <h4 class="col-title">Связь и соцсети</h4>
          <div class="social-grid">
            <a href="https://t.me/aitu_gaming_bot" target="_blank" class="social-card tg">
              <svg viewBox="0 0 24 24" width="18" height="18" fill="currentColor">
                <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm4.64 6.8c-.15 1.58-.8 5.42-1.13 7.19-.14.75-.42 1-.68 1.03-.58.05-1.02-.38-1.58-.75-.88-.58-1.38-.94-2.23-1.5-.99-.65-.35-1.01.22-1.59.15-.15 2.71-2.48 2.76-2.69a.2.2 0 00-.05-.18c-.06-.05-.14-.03-.21-.02-.09.02-1.49.95-4.22 2.79-.4.27-.76.41-1.08.4-.36-.01-1.04-.2-1.55-.37-.63-.2-1.12-.31-1.08-.66.02-.18.27-.36.75-.55 2.92-1.27 4.86-2.11 5.83-2.51 2.78-1.16 3.35-1.36 3.73-1.36.08 0 .27.02.39.12.1.08.13.19.14.27-.01.06.01.24 0 .38z"/>
              </svg>
              <span>Telegram Bot</span>
            </a>
            <a href="https://instagram.com/aitu_gaming" target="_blank" class="social-card ig">
              <svg viewBox="0 0 24 24" width="18" height="18" fill="currentColor">
                <path d="M12 2.163c3.204 0 3.584.012 4.85.07 3.252.148 4.771 1.691 4.919 4.919.058 1.265.069 1.645.069 4.849 0 3.205-.012 3.584-.069 4.849-.149 3.225-1.664 4.771-4.919 4.919-1.266.058-1.644.07-4.85.07-3.204 0-3.584-.012-4.849-.07-3.26-.149-4.771-1.699-4.919-4.92-.058-1.265-.07-1.644-.07-4.849 0-3.204.013-3.583.07-4.849.149-3.227 1.664-4.771 4.919-4.919 1.266-.057 1.645-.069 4.849-.069zm0-2.163c-3.259 0-3.667.014-4.947.072-4.358.2-6.78 2.618-6.98 6.98-.059 1.281-.073 1.689-.073 4.948 0 3.259.014 3.668.072 4.948.2 4.358 2.618 6.78 6.98 6.98 1.281.058 1.689.072 4.948.072 3.259 0 3.668-.014 4.948-.072 4.354-.2 6.782-2.618 6.979-6.98.059-1.28.073-1.689.073-4.948 0-3.259-.014-3.667-.072-4.947-.196-4.354-2.617-6.78-6.979-6.98-1.281-.059-1.69-.073-4.949-.073zm0 5.838c-3.403 0-6.162 2.759-6.162 6.162s2.759 6.163 6.162 6.163 6.162-2.759 6.162-6.163c0-3.403-2.759-6.162-6.162-6.162zm0 10.162c-2.209 0-4-1.79-4-4 0-2.209 1.791-4 4-4s4 1.791 4 4c0 2.21-1.791 4-4 4zm6.406-11.845c-.796 0-1.441.645-1.441 1.44s.645 1.44 1.441 1.44c.795 0 1.439-.645 1.439-1.44s-.644-1.44-1.439-1.44z"/>
              </svg>
              <span>Instagram</span>
            </a>
          </div>
          <div class="support-email">
            <span>Email: </span>
            <a href="mailto:aitu.gaming.hub@gmail.com">aitu.gaming.hub@gmail.com</a>
          </div>
        </div>
      </div>

      <!-- Bottom Bar -->
      <div class="footer-bottom">
        <div class="copy">
          © 2026 AITU Gaming Hub. Astana IT University Esports Organization. All rights reserved.
        </div>
        <div class="bottom-badges">
          <span class="badge-tag">AITU Student Council</span>
          <span class="badge-tag">Esports Hub v1.0</span>
        </div>
      </div>
    </div>
  </footer>
</template>

<style scoped>
.public-footer {
  background: #080b12;
  border-top: 1px solid rgba(255, 255, 255, 0.08);
  color: #94a3b8;
  padding: 60px 0 30px;
  margin-top: auto;
  width: 100%;
}

.footer-container {
  max-width: 1280px;
  margin: 0 auto;
  padding: 0 24px;
}

.footer-top {
  display: grid;
  grid-template-columns: 2fr 1fr 1fr 1.3fr;
  gap: 40px;
  padding-bottom: 40px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.06);
}

.footer-brand {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.brand-row {
  display: flex;
  align-items: center;
  gap: 12px;
}

.footer-logo {
  height: 44px;
  width: auto;
  object-fit: contain;
}

.footer-name {
  font-size: 18px;
  font-weight: 800;
  color: #ffffff;
  letter-spacing: -0.3px;
}

.footer-sub {
  font-size: 12px;
  color: #ef4444;
  font-weight: 600;
}

.footer-desc {
  font-size: 13.5px;
  line-height: 1.6;
  color: #94a3b8;
  max-width: 360px;
}

.location-badge {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  background: rgba(255, 255, 255, 0.04);
  border: 1px solid rgba(255, 255, 255, 0.07);
  padding: 7px 12px;
  border-radius: 8px;
  font-size: 12px;
  color: #cbd5e1;
  max-width: fit-content;
}

.location-badge svg {
  color: #ef4444;
}

/* Columns */
.col-title {
  font-size: 14px;
  font-weight: 700;
  color: #ffffff;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  margin-bottom: 16px;
}

.col-links {
  list-style: none;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.col-links a {
  font-size: 13.5px;
  color: #94a3b8;
  text-decoration: none;
  transition: all 0.2s ease;
}

.col-links a:hover {
  color: #ffffff;
  transform: translateX(3px);
  display: inline-block;
}

/* Socials */
.social-grid {
  display: flex;
  flex-direction: column;
  gap: 10px;
  margin-bottom: 16px;
}

.social-card {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 14px;
  border-radius: 10px;
  font-size: 13px;
  font-weight: 600;
  text-decoration: none;
  transition: all 0.2s ease;
  border: 1px solid transparent;
}

.social-card.tg {
  background: rgba(56, 189, 248, 0.1);
  color: #38bdf8;
  border-color: rgba(56, 189, 248, 0.2);
}

.social-card.tg:hover {
  background: rgba(56, 189, 248, 0.2);
}

.social-card.ig {
  background: rgba(244, 63, 94, 0.1);
  color: #fb7185;
  border-color: rgba(244, 63, 94, 0.2);
}

.social-card.ig:hover {
  background: rgba(244, 63, 94, 0.2);
}

.support-email {
  font-size: 12.5px;
  color: #64748b;
}

.support-email a {
  color: #cbd5e1;
  text-decoration: underline;
}

/* Bottom */
.footer-bottom {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding-top: 24px;
  font-size: 12.5px;
  color: #64748b;
  flex-wrap: wrap;
  gap: 16px;
}

.bottom-badges {
  display: flex;
  align-items: center;
  gap: 8px;
}

.badge-tag {
  background: rgba(255, 255, 255, 0.04);
  border: 1px solid rgba(255, 255, 255, 0.07);
  padding: 3px 8px;
  border-radius: 6px;
  font-size: 11px;
  color: #94a3b8;
}

@media (max-width: 900px) {
  .footer-top {
    grid-template-columns: 1fr;
    gap: 30px;
  }
}
</style>
