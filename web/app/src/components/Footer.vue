<template>
  <footer class="public-footer">
    <div class="footer-container">
      <div class="footer-top">
        <!-- Col 1: Brand -->
        <div class="footer-brand">
          <div class="brand-row">
            <img src="/logo.png" alt="AITU Gaming" class="footer-logo" />
            <div>
              <div class="footer-name">AITU GAMING HUB</div>
              <div class="footer-sub">Astana IT University Esports</div>
            </div>
          </div>
          <p class="footer-desc">
            Студенческий киберспортивный клуб Astana IT University. Регулярные LAN и онлайн-турниры, сборные команды и кампусный Minecraft-сервер.
          </p>
          <div class="location-badge">
            <MapPin :size="14" />
            <span>г. Астана, пр. Мангилик Ел, С1 (EXPO AITU)</span>
          </div>
        </div>

        <!-- Col 2: Navigation -->
        <div class="footer-col">
          <h4 class="col-title">Навигация</h4>
          <ul class="col-links">
            <li><router-link to="/">Главная</router-link></li>
            <li><router-link to="/tournaments">Турниры</router-link></li>
            <li><router-link to="/about">О клубе</router-link></li>
            <li><router-link to="/lootbox">Staff Reveal Box</router-link></li>
            <li><router-link to="/login">Вход для организаторов</router-link></li>
          </ul>
        </div>

        <!-- Col 3: Disciplines -->
        <div class="footer-col">
          <h4 class="col-title">Дисциплины</h4>
          <ul class="col-links">
            <li><router-link to="/tournaments">Counter-Strike 2</router-link></li>
            <li><router-link to="/tournaments">Dota 2</router-link></li>
            <li><router-link to="/tournaments">Valorant</router-link></li>
            <li><router-link to="/tournaments">Mobile Legends: BB</router-link></li>
            <li><router-link to="/tournaments">Minecraft AITU SMP</router-link></li>
          </ul>
        </div>

        <!-- Col 4: Community & Bot -->
        <div class="footer-col">
          <h4 class="col-title">Связь</h4>
          <div class="social-grid">
            <a href="https://t.me/aitu_gaming_bot" target="_blank" rel="noopener noreferrer" class="social-card">
              <Send :size="15" />
              <span>Telegram Bot</span>
            </a>
            <a href="https://instagram.com/aitu_gaming" target="_blank" rel="noopener noreferrer" class="social-card">
              <Instagram :size="15" />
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
          © 2026 AITU Gaming Hub. Astana IT University Esports.
        </div>
        <div class="bottom-badges">
          <span class="badge-tag">AITU Student Council</span>
          <span class="badge-tag">v1.0</span>
        </div>
      </div>
    </div>
  </footer>
</template>

<script setup>
import { MapPin, Send, Instagram } from 'lucide-vue-next'
</script>

<style scoped>
.public-footer {
  background: #08090C;
  border-top: 1px solid var(--surface-border);
  color: var(--text-secondary);
  padding: 48px 0 28px;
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
  padding-bottom: 36px;
  border-bottom: 1px solid var(--surface-border);
}

.footer-brand {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.brand-row {
  display: flex;
  align-items: center;
  gap: 12px;
}

.footer-logo {
  height: 38px;
  width: auto;
  object-fit: contain;
}

.footer-name {
  font-family: var(--font-display);
  font-size: 15px;
  font-weight: 700;
  color: var(--text-primary);
  letter-spacing: 0.02em;
}

.footer-sub {
  font-family: var(--font-mono);
  font-size: 11px;
  color: var(--accent);
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.06em;
}

.footer-desc {
  font-size: 13px;
  line-height: 1.6;
  color: var(--text-secondary);
  max-width: 360px;
}

.location-badge {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  background: var(--surface-bg);
  border: 1px solid var(--surface-border);
  padding: 6px 10px;
  border-radius: var(--radius-sm);
  font-size: 12px;
  color: var(--text-secondary);
  max-width: fit-content;
}

.location-badge svg {
  color: var(--accent);
}

.col-title {
  font-family: var(--font-mono);
  font-size: 11px;
  font-weight: 700;
  color: var(--text-primary);
  text-transform: uppercase;
  letter-spacing: 0.1em;
  margin-bottom: 14px;
}

.col-links {
  list-style: none;
  display: flex;
  flex-direction: column;
  gap: 9px;
}

.col-links a {
  font-size: 13px;
  color: var(--text-secondary);
  transition: color 150ms ease;
}

.col-links a:hover {
  color: var(--accent);
}

.social-grid {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-bottom: 14px;
}

.social-card {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 12px;
  border-radius: var(--radius-sm);
  font-size: 13px;
  font-weight: 600;
  background: var(--surface-bg);
  color: var(--text-primary);
  border: 1px solid var(--surface-border);
  transition: border-color 150ms ease, background 150ms ease;
}

.social-card:hover {
  background: var(--surface-hover);
  border-color: var(--accent-border);
  color: var(--accent);
}

.support-email {
  font-size: 12px;
  color: var(--text-muted);
}

.support-email a {
  color: var(--text-secondary);
  text-decoration: underline;
}

.footer-bottom {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding-top: 20px;
  font-size: 12px;
  color: var(--text-muted);
  flex-wrap: wrap;
  gap: 16px;
}

.bottom-badges {
  display: flex;
  align-items: center;
  gap: 8px;
}

.badge-tag {
  font-family: var(--font-mono);
  background: var(--surface-bg);
  border: 1px solid var(--surface-border);
  padding: 3px 8px;
  border-radius: var(--radius-sm);
  font-size: 11px;
  color: var(--text-secondary);
}

@media (max-width: 900px) {
  .footer-top {
    grid-template-columns: 1fr;
    gap: 28px;
  }
}
</style>
