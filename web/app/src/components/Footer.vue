<template>
  <footer class="public-footer">
    <div class="wrap">
      <div class="footer-top">
        <div class="footer-brand">
          <img src="/logo.png" alt="AITU Gaming" class="footer-logo" />
          <p class="footer-desc">
            Студенческий киберспортивный клуб Astana IT University. LAN и онлайн-турниры,
            сборные команды и кампусный Minecraft-сервер.
          </p>
          <div class="location">
            <MapPin :size="15" />
            <span>Астана, пр. Мангилик Ел, С1 (EXPO, блок AITU)</span>
          </div>
        </div>

        <nav class="footer-col" aria-label="Навигация">
          <h4 class="col-title">Навигация</h4>
          <ul class="col-links">
            <li><router-link to="/">Главная</router-link></li>
            <li><router-link to="/tournaments">Турниры</router-link></li>
            <li><router-link to="/about">О клубе</router-link></li>
            <li><router-link to="/lootbox">Staff Reveal Box</router-link></li>
            <li><router-link to="/login">Вход для организаторов</router-link></li>
          </ul>
        </nav>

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

        <div class="footer-col">
          <h4 class="col-title">Связь</h4>
          <ul class="col-links">
            <li>
              <a href="https://t.me/aitu_gaming_bot" target="_blank" rel="noopener noreferrer" class="icon-link">
                <Send :size="15" /><span>Telegram-бот</span>
              </a>
            </li>
            <li>
              <a href="https://instagram.com/aitu_gaming" target="_blank" rel="noopener noreferrer" class="icon-link">
                <Instagram :size="15" /><span>Instagram</span>
              </a>
            </li>
            <li>
              <a href="mailto:aitu.gaming.hub@gmail.com" class="icon-link">
                <Mail :size="15" /><span>aitu.gaming.hub@gmail.com</span>
              </a>
            </li>
          </ul>
        </div>
      </div>

      <div class="footer-bottom">
        <span>© 2026 AITU Gaming. Astana IT University Esports.</span>
        <span class="made">
          <i class="pixel-heart"></i>
          <span>При поддержке Студенческого совета AITU</span>
        </span>
      </div>
    </div>
  </footer>
</template>

<script setup>
import { MapPin, Send, Instagram, Mail } from 'lucide-vue-next'
</script>

<style scoped>
.public-footer {
  margin-top: auto;
  background: var(--ink-950);
  border-top: 1px solid var(--surface-border);
  padding: 3.5rem 0 calc(1.5rem + var(--sab));
}

.footer-top {
  display: grid;
  grid-template-columns: minmax(0, 1.6fr) repeat(3, minmax(0, 1fr));
  gap: 2.5rem;
  padding-bottom: 2.5rem;
}

.footer-logo {
  height: 40px;
  width: auto;
  display: block;
  margin-bottom: 1.25rem;
}

.footer-desc {
  max-width: 40ch;
  font-size: 0.92rem;
  line-height: 1.6;
  color: var(--text-secondary);
  margin-bottom: 1.25rem;
}

.location {
  display: inline-flex;
  align-items: flex-start;
  gap: 0.5rem;
  font-size: 0.85rem;
  color: var(--text-muted);
}

.location svg {
  flex-shrink: 0;
  margin-top: 0.15rem;
  color: var(--signal);
}

.col-title {
  font-family: var(--font-display);
  font-size: 1.25rem;
  font-weight: 800;
  text-transform: uppercase;
  color: var(--chalk);
  margin-bottom: 1rem;
}

.col-links {
  list-style: none;
  display: flex;
  flex-direction: column;
  gap: 0.6rem;
}

.col-links a {
  font-size: 0.9rem;
  color: var(--text-secondary);
  transition: color 0.2s ease;
  word-break: break-word;
}

.col-links a:hover {
  color: var(--chalk);
}

.icon-link {
  display: inline-flex;
  align-items: center;
  gap: 0.55rem;
}

.icon-link svg {
  flex-shrink: 0;
  color: var(--text-muted);
}

.icon-link:hover svg {
  color: var(--signal);
}

.footer-bottom {
  display: flex;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 0.75rem 2rem;
  padding-top: 1.5rem;
  border-top: 1px solid var(--surface-border);
  font-size: 0.82rem;
  color: var(--text-muted);
}

.made {
  display: inline-flex;
  align-items: center;
  gap: 0.55rem;
}

@media (max-width: 900px) {
  .footer-top {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .footer-brand {
    grid-column: 1 / -1;
  }
}

@media (max-width: 480px) {
  .footer-top {
    grid-template-columns: 1fr;
    gap: 2rem;
  }
}
</style>
