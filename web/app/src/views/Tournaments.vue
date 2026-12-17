<template>
  <div class="tournaments-page">
    <Navbar />

    <!-- HERO -->
    <section class="t-hero">
      <div class="t-hero-arcs"><SignalArcs /></div>
      <div class="wrap">
        <nav class="hero-breadcrumb" aria-label="Breadcrumb">
          <router-link to="/" class="crumb-link">Главная</router-link>
          <span class="crumb-sep">/</span>
          <span class="crumb-curr">{{ pageHeadingTitle }}</span>
        </nav>

        <h1 class="hero-title">Турниры</h1>

        <div class="plate hero-plate">
          <span class="plate-tab"><i class="pixel-heart beat"></i></span>
          <span class="plate-text">Официальный киберспортивный сезон AITU 2026</span>
        </div>

        <p class="hero-description">
          Студенческие чемпионаты, открытые лиги, факультетские батлы и LAN-плей-офф
          в университетском киберклубе. Регистрация команд идёт через Telegram-бота.
        </p>

        <dl class="scoreboard">
          <div class="score-cell">
            <dt>Всего соревнований</dt>
            <dd>{{ stats.total_tournaments || total || 0 }}</dd>
          </div>
          <div class="score-cell is-live">
            <dt>Предстоящие</dt>
            <dd>{{ stats.upcoming_tournaments || 0 }}</dd>
          </div>
          <div class="score-cell">
            <dt>Дисциплин в клубе</dt>
            <dd>{{ stats.active_disciplines || availableDisciplines.length }}</dd>
          </div>
          <div class="score-cell score-text">
            <dt>Где играем</dt>
            <dd>Арена C1.3 и онлайн</dd>
          </div>
        </dl>

        <div class="hero-cta-group">
          <a :href="`https://t.me/${botUsername}`" target="_blank" rel="noopener noreferrer" class="btn-signal">
            <Send :size="17" />
            <span>Зарегистрировать команду</span>
          </a>
          <router-link to="/about" class="btn-line">
            <FileText :size="17" />
            <span>Регламент клуба</span>
          </router-link>
        </div>
      </div>
    </section>

    <main class="page-container">
      <div class="wrap">
        <!-- FILTERS -->
        <section class="filter-panel" aria-label="Фильтры турниров">
          <div class="filter-top">
            <div class="status-tabs" role="tablist">
              <button
                v-for="st in statusOptions"
                :key="st.key"
                role="tab"
                :aria-selected="selectedStatus === st.key"
                :class="['status-tab', { active: selectedStatus === st.key }]"
                @click="selectStatus(st.key)"
              >
                {{ st.label }}
              </button>
            </div>

            <div class="bar-right">
              <label class="select-wrap">
                <span class="sr-only">Сортировка</span>
                <select v-model="sortBy" class="t-select">
                  <option value="date_asc">Сначала ранние</option>
                  <option value="date_desc">Сначала поздние</option>
                </select>
                <ChevronDown :size="16" class="select-chevron" />
              </label>

              <div class="view-toggle" role="group" aria-label="Вид списка">
                <button
                  :class="['toggle-btn', { active: currentView === 'table' }]"
                  @click="currentView = 'table'"
                  title="Таблица"
                  :aria-pressed="currentView === 'table'"
                >
                  <List :size="16" />
                  <span>Таблица</span>
                </button>
                <button
                  :class="['toggle-btn', { active: currentView === 'grid' }]"
                  @click="currentView = 'grid'"
                  title="Карточки"
                  :aria-pressed="currentView === 'grid'"
                >
                  <LayoutGrid :size="16" />
                  <span>Карточки</span>
                </button>
              </div>
            </div>
          </div>

          <div class="filter-bottom">
            <div class="search-box">
              <Search :size="17" class="search-svg" />
              <input
                v-model="searchQuery"
                @input="onSearchInput"
                type="text"
                placeholder="Поиск: CS2, 2v2, BO3"
                class="search-field"
                aria-label="Поиск турниров"
              />
              <button v-if="searchQuery" @click="searchQuery = ''; fetchTournaments()" class="clear-search" aria-label="Очистить поиск">
                <X :size="16" />
              </button>
            </div>

            <div class="disc-chips scroll-touch">
              <button
                :class="['disc-chip', { active: selectedDiscipline === 'ALL' }]"
                @click="selectDiscipline('ALL')"
              >
                Все игры
              </button>
              <button
                v-for="disc in availableDisciplines"
                :key="disc.slug"
                :class="['disc-chip', { active: selectedDiscipline === disc.slug }]"
                @click="selectDiscipline(disc.slug)"
              >
                <GameLogo :discipline="disc.slug" :size="18" />
                <span>{{ disc.name }}</span>
              </button>
            </div>

            <!-- Legacy select kept for keyboard users and narrow screens -->
            <label class="select-wrap disc-select">
              <span class="sr-only">Дисциплина</span>
              <select v-model="selectedDiscipline" @change="fetchTournaments" class="t-select">
                <option value="ALL">Все дисциплины</option>
                <option v-for="d in availableDisciplines" :key="d.slug" :value="d.slug">
                  {{ d.name }}
                </option>
              </select>
              <ChevronDown :size="16" class="select-chevron" />
            </label>
          </div>
        </section>

        <div class="layout-grid">
          <div class="main-column">
            <div v-if="loading" class="state-container">
              <div class="loader-bars"><i></i><i></i><i></i></div>
              <span>Загружаем расписание…</span>
            </div>

            <div v-else-if="filteredTournaments.length === 0" class="state-container">
              <Gamepad2 :size="34" class="empty-icon" />
              <h4>Турниров с такими фильтрами нет</h4>
              <p>Сбросьте фильтры или выберите другую дисциплину.</p>
              <button @click="resetFilters" class="btn-line">Сбросить фильтры</button>
            </div>

            <!-- TABLE VIEW -->
            <div v-else-if="currentView === 'table'" class="table-card">
              <table class="esports-table">
                <thead>
                  <tr>
                    <th class="col-date">Дата</th>
                    <th class="col-name">Турнир</th>
                    <th class="col-format">Формат</th>
                    <th class="col-status">Статус</th>
                    <th class="col-action"><span class="sr-only">Действия</span></th>
                  </tr>
                </thead>
                <tbody>
                  <tr
                    v-for="t in sortedTournaments"
                    :key="t.id"
                    :class="{ 'row-past': t.is_past }"
                    @click="openModal(t)"
                  >
                    <td class="col-date">
                      <div class="date-tile">
                        <span class="date-day">{{ dateDay(t.booking_date) }}</span>
                        <span class="date-month">{{ dateMonth(t.booking_date) }}</span>
                      </div>
                    </td>
                    <td class="col-name">
                      <div class="event-title-wrap">
                        <GameLogo :discipline="t.discipline" :size="32" />
                        <div class="event-text">
                          <span class="event-title">{{ t.title }}</span>
                          <span class="event-sub">
                            {{ t.creator_name || 'AITU Esports' }}
                            <span class="date-rel" :class="getDaysClass(t.days_until)">{{ formatDaysUntil(t.days_until) }}</span>
                          </span>
                        </div>
                      </div>
                    </td>
                    <td class="col-format">
                      <span class="format-badge">{{ t.format_label }}</span>
                    </td>
                    <td class="col-status">
                      <span class="status-wrap" :class="t.is_past ? 'status-past' : `status-${(t.status || '').toLowerCase()}`">
                        <i v-if="!t.is_past && t.status === 'APPROVED'" class="pixel-heart"></i>
                        <i v-else class="status-dot"></i>
                        <span>{{ formatStatus(t) }}</span>
                      </span>
                    </td>
                    <td class="col-action">
                      <div class="action-cell-btns" @click.stop>
                        <button @click="openModal(t)" class="btn-subtle">Детали</button>
                        <a
                          v-if="!t.is_past"
                          :href="t.bot_registration_url"
                          target="_blank"
                          rel="noopener noreferrer"
                          class="btn-row-register"
                        >
                          Регистрация
                        </a>
                      </div>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>

            <!-- CARDS VIEW -->
            <div v-else-if="currentView === 'grid'" class="cards-grid">
              <article
                v-for="t in sortedTournaments"
                :key="t.id"
                class="event-card"
                :class="{ 'card-past': t.is_past }"
              >
                <header class="event-card-top">
                  <GameLogo :discipline="t.discipline" :size="30" />
                  <span class="card-disc-name">{{ t.discipline }}</span>
                  <span class="card-date">{{ formatDate(t.booking_date) }}</span>
                </header>

                <h3 class="event-card-title" @click="openModal(t)">{{ t.title }}</h3>

                <div class="event-card-meta">
                  <span class="format-badge">{{ t.format_label }}</span>
                  <span class="status-wrap" :class="t.is_past ? 'status-past' : `status-${(t.status || '').toLowerCase()}`">
                    <i v-if="!t.is_past && t.status === 'APPROVED'" class="pixel-heart"></i>
                    <i v-else class="status-dot"></i>
                    <span>{{ formatStatus(t) }}</span>
                  </span>
                </div>
                <p class="card-host">
                  {{ t.creator_name || 'AITU Esports' }}
                  <span class="date-rel" :class="getDaysClass(t.days_until)">{{ formatDaysUntil(t.days_until) }}</span>
                </p>

                <footer class="event-card-footer">
                  <button @click="openModal(t)" class="btn-subtle">Подробнее</button>
                  <a
                    v-if="!t.is_past"
                    :href="t.bot_registration_url"
                    target="_blank"
                    rel="noopener noreferrer"
                    class="btn-row-register"
                  >
                    Регистрация
                  </a>
                  <span v-else class="btn-row-register disabled">Завершён</span>
                </footer>
              </article>
            </div>
          </div>

          <!-- SIDEBAR -->
          <aside class="sidebar-column">
            <div class="widget-box">
              <h3 class="widget-title">Ближайшие турниры</h3>

              <p v-if="featuredTournaments.length === 0" class="widget-empty">
                Открытых регистраций сейчас нет. Новые турниры появляются здесь и в боте.
              </p>

              <ul v-else class="widget-list">
                <li
                  v-for="t in featuredTournaments"
                  :key="t.id"
                  class="featured-item"
                >
                  <div class="featured-top">
                    <GameLogo :discipline="t.discipline" :size="20" />
                    <span class="featured-date">{{ formatDate(t.booking_date) }}</span>
                    <span class="featured-rel" :class="getDaysClass(t.days_until)">{{ formatDaysUntil(t.days_until) }}</span>
                  </div>
                  <button class="featured-title" @click="openModal(t)">{{ t.title }}</button>
                  <div class="featured-footer">
                    <span class="format-mini">{{ t.format_label }}</span>
                    <a
                      :href="t.bot_registration_url"
                      target="_blank"
                      rel="noopener noreferrer"
                      class="btn-mini-register"
                    >
                      Регистрация
                      <ArrowUpRight :size="14" />
                    </a>
                  </div>
                </li>
              </ul>
            </div>

            <div class="widget-box">
              <h3 class="widget-title">Дисциплины клуба</h3>
              <ul class="disc-directory">
                <li v-for="d in availableDisciplines" :key="d.slug">
                  <button
                    class="disc-row"
                    :class="{ active: selectedDiscipline === d.slug }"
                    @click="selectDiscipline(d.slug)"
                  >
                    <GameLogo :discipline="d.slug" :size="22" />
                    <span class="disc-name">{{ d.name }}</span>
                    <span class="disc-count">{{ countByDiscipline(d.slug) }}</span>
                  </button>
                </li>
              </ul>
            </div>

            <div class="widget-tg">
              <div class="tg-head">
                <span class="tg-tab"><Send :size="18" /></span>
                <h4 class="tg-title">Telegram-бот клуба</h4>
              </div>
              <p class="tg-desc">
                Регистрируйте команды, подтверждайте штрихкод AITU и следите за статусом матчей прямо в мессенджере.
              </p>
              <a :href="`https://t.me/${botUsername}`" target="_blank" rel="noopener noreferrer" class="btn-signal tg-btn">
                <span>Открыть @{{ botUsername }}</span>
              </a>
            </div>
          </aside>
        </div>
      </div>
    </main>

    <!-- MODAL -->
    <transition name="modal">
      <div v-if="activeModalTournament" class="modal-overlay" @click.self="closeModal">
        <div class="modal" role="dialog" aria-modal="true" :aria-label="activeModalTournament.title">
          <div class="modal-top">
            <div class="plate modal-plate">
              <span class="plate-tab"><GameLogo :discipline="activeModalTournament.discipline" :size="24" /></span>
              <span class="modal-disc-label">{{ activeModalTournament.discipline }}</span>
            </div>
            <button @click="closeModal" class="btn-close" aria-label="Закрыть">
              <X :size="20" />
            </button>
          </div>

          <div class="modal-content">
            <h2 class="modal-heading">{{ activeModalTournament.title }}</h2>

            <dl class="meta-grid">
              <div class="meta-cell">
                <dt class="meta-k">Дата проведения</dt>
                <dd class="meta-v">{{ formatDate(activeModalTournament.booking_date) }}</dd>
                <dd class="meta-s" :class="getDaysClass(activeModalTournament.days_until)">
                  {{ formatDaysUntil(activeModalTournament.days_until) }}
                </dd>
              </div>
              <div class="meta-cell">
                <dt class="meta-k">Дисциплина</dt>
                <dd class="meta-v">{{ activeModalTournament.discipline }}</dd>
              </div>
              <div class="meta-cell">
                <dt class="meta-k">Формат</dt>
                <dd class="meta-v">{{ activeModalTournament.format_label }}</dd>
              </div>
              <div class="meta-cell">
                <dt class="meta-k">Статус</dt>
                <dd class="meta-v">{{ formatStatus(activeModalTournament) }}</dd>
              </div>
              <div class="meta-cell">
                <dt class="meta-k">Организатор</dt>
                <dd class="meta-v">{{ activeModalTournament.creator_name || 'AITU Esports' }}</dd>
              </div>
              <div class="meta-cell">
                <dt class="meta-k">Локация</dt>
                <dd class="meta-v">{{ getLocationFromFormat(activeModalTournament.event_format) }}</dd>
              </div>
            </dl>

            <a
              v-if="activeModalTournament.rulebook_url"
              :href="activeModalTournament.rulebook_url"
              target="_blank"
              rel="noopener noreferrer"
              class="link-rulebook"
            >
              <FileText :size="17" />
              <span>Открыть регламент турнира</span>
              <ArrowUpRight :size="15" />
            </a>

            <div class="registration-guide">
              <h4 class="guide-title">Как принять участие</h4>
              <ol class="guide-steps">
                <li class="step-item">
                  <span class="step-num">1</span>
                  <div class="step-desc">
                    <strong>Откройте Telegram-бота</strong>
                    <span>Запустите официального бота AITU Gaming.</span>
                  </div>
                </li>
                <li class="step-item">
                  <span class="step-num">2</span>
                  <div class="step-desc">
                    <strong>Подтвердите статус студента</strong>
                    <span>Штрихкод AITU и код с университетской почты.</span>
                  </div>
                </li>
                <li class="step-item">
                  <span class="step-num">3</span>
                  <div class="step-desc">
                    <strong>Зарегистрируйте состав</strong>
                    <span>Никнеймы игроков и контакт капитана.</span>
                  </div>
                </li>
              </ol>
            </div>
          </div>

          <div class="modal-actions">
            <button @click="closeModal" class="btn-line">Закрыть</button>
            <a
              v-if="!activeModalTournament.is_past"
              :href="activeModalTournament.bot_registration_url"
              target="_blank"
              rel="noopener noreferrer"
              class="btn-signal"
            >
              <Send :size="16" />
              <span>Регистрация в боте</span>
            </a>
            <span v-else class="btn-disabled">Турнир завершён</span>
          </div>
        </div>
      </div>
    </transition>

    <Footer />
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'
import Navbar from '../components/Navbar.vue'
import Footer from '../components/Footer.vue'
import GameLogo from '../components/GameLogo.vue'
import SignalArcs from '../components/SignalArcs.vue'
import { Send, FileText, Search, X, List, LayoutGrid, ChevronDown, Gamepad2, ArrowUpRight } from 'lucide-vue-next'

const router = useRouter()

const tournaments = ref([])
const total = ref(0)
const loading = ref(true)
const botUsername = ref('aitu_gaming_bot')
const stats = ref({
  total_tournaments: 0,
  upcoming_tournaments: 0,
  active_disciplines: 0,
  disciplines: []
})

const currentView = ref('table')
const searchQuery = ref('')
const selectedDiscipline = ref('ALL')
const selectedStatus = ref('ALL')
const sortBy = ref('date_asc')

const activeModalTournament = ref(null)

const pageHeadingTitle = computed(() => {
  if (selectedStatus.value === 'PAST') return 'Завершенные турниры'
  if (selectedStatus.value === 'UPCOMING') return 'Предстоящие турниры'
  return 'Все турниры'
})

const availableDisciplines = [
  { slug: 'CS2', name: 'Counter-Strike 2' },
  { slug: 'DOTA2', name: 'Dota 2' },
  { slug: 'VALORANT', name: 'Valorant' },
  { slug: 'FIFA', name: 'EA Sports FC' },
  { slug: 'PUBG', name: 'PUBG Mobile' },
  { slug: 'MLBB', name: 'Mobile Legends' },
  { slug: 'OTHER', name: 'Другие игры' },
]

const statusOptions = [
  { key: 'ALL', label: 'Все события' },
  { key: 'UPCOMING', label: 'Предстоящие' },
  { key: 'PAST', label: 'Завершенные' },
]

const fetchTournaments = async () => {
  loading.value = true
  try {
    const params = { limit: 100, offset: 0 }
    if (selectedDiscipline.value && selectedDiscipline.value !== 'ALL') {
      params.discipline = selectedDiscipline.value
    }
    if (selectedStatus.value && selectedStatus.value !== 'ALL') {
      params.status = selectedStatus.value
    }
    if (searchQuery.value.trim()) {
      params.query = searchQuery.value.trim()
    }

    const response = await axios.get('/api/tournaments', { params })
    let items = response.data.items || []
    if (response.data.bot_username) {
      botUsername.value = response.data.bot_username
    }
    if (response.data.stats) {
      stats.value = response.data.stats
    }

    tournaments.value = items
    total.value = response.data.total || items.length
  } catch (error) {
    console.error('Failed to load tournaments:', error)
    tournaments.value = []
    total.value = 0
  } finally {
    loading.value = false
  }
}

const filteredTournaments = computed(() => {
  let list = tournaments.value
  if (searchQuery.value.trim()) {
    const q = searchQuery.value.toLowerCase().trim()
    list = list.filter(t => 
      t.title.toLowerCase().includes(q) ||
      t.discipline.toLowerCase().includes(q) ||
      (t.format_label && t.format_label.toLowerCase().includes(q))
    )
  }
  return list
})

const sortedTournaments = computed(() => {
  const list = [...filteredTournaments.value]
  if (sortBy.value === 'date_asc') {
    return list.sort((a, b) => new Date(a.booking_date) - new Date(b.booking_date))
  } else {
    return list.sort((a, b) => new Date(b.booking_date) - new Date(a.booking_date))
  }
})

const featuredTournaments = computed(() => {
  return tournaments.value.filter(t => !t.is_past && t.status === 'APPROVED').slice(0, 4)
})

const countByDiscipline = (slug) => {
  return tournaments.value.filter(t => t.discipline.toUpperCase() === slug.toUpperCase()).length
}

const selectDiscipline = (disc) => {
  selectedDiscipline.value = disc
  fetchTournaments()
}

const selectStatus = (st) => {
  selectedStatus.value = st
  fetchTournaments()
}

let searchTimer = null
const onSearchInput = () => {
  clearTimeout(searchTimer)
  searchTimer = setTimeout(() => {
    fetchTournaments()
  }, 300)
}

const resetFilters = () => {
  searchQuery.value = ''
  selectedDiscipline.value = 'ALL'
  selectedStatus.value = 'ALL'
  fetchTournaments()
}

const openModal = (t) => { activeModalTournament.value = t }
const closeModal = () => { activeModalTournament.value = null }

const formatDate = (dateStr) => {
  if (!dateStr) return 'TBA'
  try {
    const d = new Date(dateStr)
    return d.toLocaleDateString('ru-RU', { day: '2-digit', month: 'short', year: 'numeric' })
  } catch {
    return dateStr
  }
}

const formatDaysUntil = (days) => {
  if (days === undefined || days === null) return ''
  if (days < 0) return 'Завершен'
  if (days === 0) return 'Сегодня'
  if (days === 1) return 'Завтра'
  return `Через ${days} дн.`
}

const getDaysClass = (days) => {
  if (days === undefined || days === null) return ''
  if (days < 0) return 'text-muted'
  if (days === 0 || days === 1) return 'text-red'
  return ''
}

const formatStatus = (t) => {
  if (t.is_past) return 'Завершен'
  const map = {
    APPROVED: 'Открыта регистрация',
    PENDING: 'На модерации',
    REJECTED: 'Закрыт',
    CANCELLED: 'Отменен',
  }
  return map[t.status] || t.status
}

const getLocationFromFormat = (fmt) => {
  if (!fmt) return 'Online'
  if (fmt.toLowerCase().includes('lan')) return 'LAN C.1.3.267P'
  if (fmt.toLowerCase().includes('hybrid')) return 'Online + LAN Final'
  return 'Online'
}

// Date tile helpers (display only)
const dateDay = (dateStr) => {
  if (!dateStr) return '—'
  const d = new Date(dateStr)
  return isNaN(d) ? '—' : String(d.getDate()).padStart(2, '0')
}

const dateMonth = (dateStr) => {
  if (!dateStr) return 'TBA'
  const d = new Date(dateStr)
  return isNaN(d) ? '' : d.toLocaleDateString('ru-RU', { month: 'short' }).replace('.', '')
}

onMounted(() => {
  fetchTournaments()
})
</script>

<style scoped>
.tournaments-page {
  min-height: 100%;
  display: flex;
  flex-direction: column;
  background: var(--bg-color);
}

.sr-only {
  position: absolute;
  width: 1px;
  height: 1px;
  overflow: hidden;
  clip: rect(0 0 0 0);
  white-space: nowrap;
}

/* ---------- HERO ---------- */
.t-hero {
  position: relative;
  overflow: hidden;
  padding: clamp(2.25rem, 5vw, 3.5rem) 0 clamp(2.5rem, 5vw, 3.5rem);
  border-bottom: 1px solid var(--surface-border);
  background: radial-gradient(ellipse 50% 90% at 92% 30%, var(--ink-800) 0%, transparent 70%);
}

.t-hero-arcs {
  position: absolute;
  right: -14%;
  top: -40%;
  width: min(62vw, 720px);
  aspect-ratio: 1;
  color: var(--ink-700);
  opacity: 0.8;
  pointer-events: none;
}

.t-hero .wrap {
  position: relative;
}

.hero-breadcrumb {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  font-size: 0.85rem;
  color: var(--text-muted);
  margin-bottom: 1.25rem;
}

.crumb-link:hover {
  color: var(--chalk);
}

.crumb-curr {
  color: var(--text-secondary);
}

.hero-title {
  font-size: clamp(4rem, 12vw, 9rem);
  font-weight: 900;
  line-height: 0.82;
  text-transform: uppercase;
  color: var(--chalk);
  margin-bottom: 1.25rem;
  animation: rise-in 0.8s var(--ease-out) both;
}

@keyframes rise-in {
  from { opacity: 0; transform: translateY(24px); }
  to { opacity: 1; transform: none; }
}

.hero-plate {
  min-height: 44px;
  max-width: 100%;
  margin-bottom: 1.5rem;
  animation: plate-wipe 0.7s var(--ease-wipe) 0.35s both;
}

.hero-plate .plate-tab {
  width: 44px;
  padding: 0;
}

.hero-plate .pixel-heart {
  --heart: #fff;
  transform: scale(1.5);
}

.hero-plate .pixel-heart.beat {
  animation: none;
}

.plate-text {
  display: flex;
  align-items: center;
  padding: 0.5rem 0.25rem 0.5rem 0.9rem;
  font-size: 0.98rem;
  font-weight: 600;
  line-height: 1.3;
}

@keyframes plate-wipe {
  from { clip-path: polygon(0 0, 0 0, 0 100%, 0 100%); }
  to { clip-path: polygon(0 0, 100% 0, calc(100% - var(--cut)) 100%, 0 100%); }
}

.hero-description {
  max-width: 60ch;
  font-size: 1.02rem;
  line-height: 1.65;
  color: var(--text-secondary);
  margin-bottom: 2rem;
}

/* Scoreboard */
.scoreboard {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr)) minmax(0, 1.3fr);
  max-width: 860px;
  border: 1px solid var(--surface-border);
  background: rgba(var(--ink-rgb), 0.6);
  margin-bottom: 2rem;
}

.score-cell {
  display: flex;
  flex-direction: column-reverse;
  justify-content: flex-end;
  gap: 0.35rem;
  padding: 1rem 1.25rem 1.1rem;
  border-right: 1px solid var(--surface-border);
}

.score-cell:last-child {
  border-right: 0;
}

.score-cell dt {
  font-size: 0.8rem;
  color: var(--text-muted);
}

.score-cell dd {
  font-family: var(--font-display);
  font-size: 3rem;
  font-weight: 800;
  line-height: 0.9;
  color: var(--chalk);
  font-variant-numeric: tabular-nums;
}

.score-cell.is-live {
  box-shadow: inset 0 3px 0 var(--signal);
}

.score-cell.is-live dd {
  color: var(--signal);
}

.score-cell.score-text dd {
  font-size: 1.7rem;
  line-height: 1;
  padding-top: 0.6rem;
}

.hero-cta-group {
  display: flex;
  flex-wrap: wrap;
  gap: 0.75rem;
}

/* ---------- FILTERS ---------- */
.page-container {
  padding: 2rem 0 4.5rem;
}

.filter-panel {
  border: 1px solid var(--surface-border);
  background: var(--ink-850);
  margin-bottom: 1.5rem;
}

.filter-top {
  display: flex;
  align-items: stretch;
  justify-content: space-between;
  gap: 1rem;
  border-bottom: 1px solid var(--surface-border);
  padding-right: 0.75rem;
}

.status-tabs {
  display: flex;
}

.status-tab {
  position: relative;
  padding: 1rem 1.25rem;
  font-size: 0.95rem;
  font-weight: 500;
  color: var(--text-secondary);
  transition: color 0.2s ease, background 0.2s ease;
}

.status-tab::after {
  content: "";
  position: absolute;
  left: 0;
  right: 0;
  bottom: -1px;
  height: 3px;
  background: var(--signal);
  transform: scaleX(0);
  transform-origin: left;
  transition: transform 0.35s var(--ease-wipe);
}

.status-tab:hover {
  color: var(--chalk);
}

.status-tab.active {
  color: var(--chalk);
  background: var(--ink-800);
}

.status-tab.active::after {
  transform: scaleX(1);
}

.bar-right {
  display: flex;
  align-items: center;
  gap: 0.6rem;
}

.select-wrap {
  position: relative;
  display: inline-flex;
  align-items: center;
}

.t-select {
  appearance: none;
  height: 40px;
  padding: 0 2.2rem 0 0.85rem;
  font-size: 0.9rem;
  color: var(--chalk);
  background: var(--ink-900);
  border: 1px solid var(--ink-600);
  border-radius: 0;
  cursor: pointer;
}

.t-select:focus {
  border-color: var(--chalk-dim);
}

.select-chevron {
  position: absolute;
  right: 0.65rem;
  color: var(--text-muted);
  pointer-events: none;
}

.view-toggle {
  display: flex;
  border: 1px solid var(--ink-600);
}

.toggle-btn {
  display: inline-flex;
  align-items: center;
  gap: 0.4rem;
  height: 38px;
  padding: 0 0.8rem;
  font-size: 0.85rem;
  font-weight: 500;
  color: var(--text-secondary);
  transition: color 0.2s ease, background 0.2s ease;
}

.toggle-btn.active {
  background: var(--chalk);
  color: var(--ink-900);
}

.toggle-btn:not(.active):hover {
  color: var(--chalk);
}

.filter-bottom {
  display: grid;
  grid-template-columns: minmax(260px, 360px) minmax(0, 1fr);
  gap: 1rem;
  align-items: center;
  padding: 0.9rem 0.75rem;
}

.search-box {
  position: relative;
  display: flex;
  align-items: center;
}

.search-svg {
  position: absolute;
  left: 0.85rem;
  color: var(--text-muted);
  pointer-events: none;
}

.search-field {
  width: 100%;
  height: 42px;
  padding: 0 2.5rem 0 2.6rem;
  font-size: 0.92rem;
  background: var(--ink-900);
  border: 1px solid var(--ink-600);
  color: var(--chalk);
  transition: border-color 0.2s ease, box-shadow 0.2s ease;
}

.search-field::placeholder {
  color: var(--text-muted);
}

.search-field:focus {
  border-color: var(--chalk-dim);
  box-shadow: inset 3px 0 0 var(--signal);
}

.clear-search {
  position: absolute;
  right: 0.4rem;
  width: 32px;
  height: 32px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  color: var(--text-muted);
}

.clear-search:hover {
  color: var(--chalk);
}

.disc-chips {
  display: flex;
  gap: 0.4rem;
  overflow-x: auto;
  padding-bottom: 2px;
  padding-right: 2rem;
  -webkit-mask-image: linear-gradient(90deg, #000 calc(100% - 2.5rem), transparent);
  mask-image: linear-gradient(90deg, #000 calc(100% - 2.5rem), transparent);
}

.disc-chip {
  display: inline-flex;
  align-items: center;
  gap: 0.45rem;
  height: 38px;
  padding: 0 0.8rem;
  flex-shrink: 0;
  font-size: 0.86rem;
  font-weight: 500;
  white-space: nowrap;
  color: var(--text-secondary);
  background: var(--ink-800);
  box-shadow: inset 0 0 0 1px transparent;
  transition: color 0.2s ease, box-shadow 0.2s ease, background 0.2s ease;
}

.disc-chip:hover {
  color: var(--chalk);
  box-shadow: inset 0 0 0 1px var(--ink-500);
}

.disc-chip.active {
  color: var(--ink-900);
  background: var(--chalk);
  box-shadow: inset 3px 0 0 var(--signal);
}

.disc-select {
  display: none;
}

/* ---------- LAYOUT ---------- */
.layout-grid {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 320px;
  gap: 1.5rem;
  align-items: start;
}

.main-column {
  min-width: 0;
}

.state-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.75rem;
  padding: 4rem 1.5rem;
  text-align: center;
  border: 1px dashed var(--ink-600);
  color: var(--text-secondary);
}

.state-container h4 {
  font-family: var(--font-display);
  font-size: 1.8rem;
  font-weight: 800;
  text-transform: uppercase;
  color: var(--chalk);
}

.state-container p {
  font-size: 0.92rem;
  margin-bottom: 0.5rem;
}

.empty-icon {
  color: var(--text-muted);
}

.loader-bars {
  display: flex;
  gap: 5px;
  height: 26px;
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

/* ---------- TABLE ---------- */
.table-card {
  border: 1px solid var(--surface-border);
  background: var(--ink-850);
  overflow-x: auto;
}

.esports-table {
  width: 100%;
  border-collapse: collapse;
  min-width: 680px;
}

.esports-table .format-badge {
  white-space: normal;
}

.esports-table .col-status .status-wrap {
  white-space: normal;
  max-width: 9.5rem;
  line-height: 1.25;
}

.esports-table td.col-action {
  padding-left: 0.25rem;
}

.esports-table thead th {
  text-align: left;
  padding: 0.8rem 1rem;
  font-size: 0.78rem;
  font-weight: 600;
  color: var(--text-muted);
  background: var(--ink-900);
  border-bottom: 1px solid var(--surface-border);
}

.esports-table tbody tr {
  position: relative;
  cursor: pointer;
  border-bottom: 1px solid var(--surface-border);
  transition: background 0.2s ease;
}

.esports-table tbody tr:last-child {
  border-bottom: 0;
}

.esports-table tbody tr:hover {
  background: var(--ink-800);
}

.esports-table tbody tr:hover .date-tile {
  box-shadow: inset 4px 0 0 var(--signal);
}

.esports-table td {
  padding: 0.85rem 0.75rem;
  vertical-align: middle;
}

.col-date {
  width: 84px;
}

.date-tile {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  width: 60px;
  height: 60px;
  background: var(--ink-900);
  border: 1px solid var(--surface-border);
  transition: box-shadow 0.25s var(--ease-out);
}

.date-day {
  font-family: var(--font-display);
  font-size: 1.9rem;
  font-weight: 800;
  line-height: 0.9;
  color: var(--chalk);
  font-variant-numeric: tabular-nums;
}

.date-month {
  font-size: 0.72rem;
  font-weight: 600;
  color: var(--text-muted);
}

.event-title-wrap {
  display: flex;
  align-items: center;
  gap: 0.85rem;
  min-width: 0;
}

.event-text {
  display: flex;
  flex-direction: column;
  gap: 0.2rem;
  min-width: 0;
}

.event-title {
  font-size: 1.02rem;
  font-weight: 600;
  color: var(--chalk);
  line-height: 1.3;
}

.event-sub {
  display: flex;
  flex-wrap: wrap;
  gap: 0.25rem 0.75rem;
  font-size: 0.82rem;
  color: var(--text-muted);
}

.date-rel {
  font-weight: 600;
  color: var(--text-secondary);
}

.date-rel.text-red {
  color: var(--signal-hot);
}

.date-rel.text-muted {
  color: var(--text-muted);
  font-weight: 500;
}

.format-badge {
  display: inline-block;
  font-size: 0.8rem;
  font-weight: 500;
  color: var(--chalk-dim);
  background: var(--ink-800);
  padding: 0.3rem 0.55rem;
  white-space: nowrap;
}

.status-wrap {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  font-size: 0.84rem;
  font-weight: 600;
  white-space: nowrap;
  color: var(--text-secondary);
}

.status-dot {
  width: 8px;
  height: 8px;
  background: currentColor;
  flex-shrink: 0;
}

.status-approved {
  color: var(--chalk);
}

.status-pending {
  color: var(--warning);
}

.status-rejected,
.status-cancelled {
  color: var(--danger);
}

.status-past {
  color: var(--text-muted);
}

.row-past .event-title,
.row-past .date-day {
  color: var(--text-secondary);
}

.col-action {
  text-align: right;
  width: 1%;
}

.action-cell-btns {
  display: inline-flex;
  gap: 0.4rem;
  justify-content: flex-end;
  cursor: default;
}

.btn-subtle {
  display: inline-flex;
  align-items: center;
  height: 36px;
  padding: 0 0.85rem;
  font-size: 0.84rem;
  font-weight: 500;
  color: var(--text-secondary);
  box-shadow: inset 0 0 0 1px var(--ink-600);
  transition: color 0.2s ease, box-shadow 0.2s ease;
  white-space: nowrap;
}

.btn-subtle:hover {
  color: var(--chalk);
  box-shadow: inset 0 0 0 1px var(--chalk-dim);
}

.btn-row-register {
  display: inline-flex;
  align-items: center;
  height: 36px;
  padding: 0 1.1rem 0 0.85rem;
  font-size: 0.84rem;
  font-weight: 600;
  white-space: nowrap;
  color: #fff;
  background-image: linear-gradient(90deg, var(--chalk) 0 50%, var(--signal) 50% 100%);
  background-size: 205% 100%;
  background-position: 100% 0;
  clip-path: polygon(0 0, 100% 0, calc(100% - 8px) 100%, 0 100%);
  transition: background-position 0.35s var(--ease-wipe), color 0.25s ease;
}

.btn-row-register:hover {
  background-position: 0 0;
  color: var(--ink-900);
}

.btn-row-register.disabled {
  background: var(--ink-800);
  color: var(--text-muted);
  clip-path: none;
  padding: 0 0.85rem;
}

/* ---------- CARDS ---------- */
.cards-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 1rem;
}

.event-card {
  position: relative;
  display: flex;
  flex-direction: column;
  gap: 0.85rem;
  padding: 1.1rem 1.15rem 1.15rem 1.3rem;
  background: var(--ink-850);
  border: 1px solid var(--surface-border);
  transition: background 0.2s ease, border-color 0.2s ease;
}

.event-card::before {
  content: "";
  position: absolute;
  left: -1px;
  top: -1px;
  bottom: -1px;
  width: 4px;
  background: var(--signal);
  transform: scaleY(0);
  transform-origin: bottom;
  transition: transform 0.3s var(--ease-wipe);
}

.event-card:hover {
  background: var(--ink-800);
  border-color: var(--surface-border-hover);
}

.event-card:hover::before {
  transform: scaleY(1);
}

.event-card-top {
  display: flex;
  align-items: center;
  gap: 0.6rem;
}

.card-disc-name {
  font-size: 0.8rem;
  font-weight: 700;
  color: var(--text-secondary);
}

.card-date {
  margin-left: auto;
  font-size: 0.8rem;
  color: var(--text-muted);
}

.event-card-title {
  font-family: var(--font-display);
  font-size: 1.75rem;
  font-weight: 800;
  line-height: 0.98;
  text-transform: uppercase;
  color: var(--chalk);
  cursor: pointer;
}

.event-card-meta {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.5rem 0.9rem;
}

.card-host {
  display: flex;
  flex-wrap: wrap;
  gap: 0.25rem 0.75rem;
  font-size: 0.82rem;
  color: var(--text-muted);
}

.event-card-footer {
  margin-top: auto;
  padding-top: 0.85rem;
  border-top: 1px solid var(--surface-border);
  display: flex;
  justify-content: space-between;
  gap: 0.5rem;
}

.card-past .event-card-title {
  color: var(--text-secondary);
}

/* ---------- SIDEBAR ---------- */
.sidebar-column {
  display: flex;
  flex-direction: column;
  gap: 1rem;
  position: sticky;
  top: 1rem;
}

.widget-box {
  border: 1px solid var(--surface-border);
  background: var(--ink-850);
}

.widget-title {
  font-family: var(--font-display);
  font-size: 1.45rem;
  font-weight: 800;
  text-transform: uppercase;
  color: var(--chalk);
  padding: 0.9rem 1.1rem 0.75rem;
  border-bottom: 1px solid var(--surface-border);
}

.widget-empty {
  padding: 1rem 1.1rem 1.2rem;
  font-size: 0.88rem;
  color: var(--text-muted);
}

.widget-list {
  list-style: none;
}

.featured-item {
  padding: 0.85rem 1.1rem;
  border-bottom: 1px solid var(--surface-border);
}

.featured-item:last-child {
  border-bottom: 0;
}

.featured-top {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  font-size: 0.78rem;
  color: var(--text-muted);
}

.featured-rel {
  margin-left: auto;
  font-size: 0.78rem;
  font-weight: 600;
  color: var(--text-secondary);
}

.featured-rel.text-red {
  color: var(--signal-hot);
}

.featured-title {
  display: block;
  margin: 0.4rem 0 0.5rem;
  font-size: 0.98rem;
  font-weight: 600;
  text-align: left;
  color: var(--chalk);
  line-height: 1.3;
}

.featured-title:hover {
  text-decoration: underline;
  text-decoration-color: var(--signal);
  text-underline-offset: 3px;
}

.featured-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.5rem;
}

.format-mini {
  font-size: 0.76rem;
  color: var(--text-muted);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.btn-mini-register {
  display: inline-flex;
  align-items: center;
  gap: 0.2rem;
  font-size: 0.8rem;
  font-weight: 600;
  color: var(--signal-hot);
  white-space: nowrap;
}

.btn-mini-register:hover {
  color: var(--chalk);
}

.disc-directory {
  list-style: none;
  padding: 0.35rem 0;
}

.disc-row {
  width: 100%;
  display: flex;
  align-items: center;
  gap: 0.75rem;
  padding: 0.55rem 1.1rem;
  font-size: 0.9rem;
  color: var(--text-secondary);
  text-align: left;
  transition: background 0.2s ease, color 0.2s ease, box-shadow 0.2s ease;
}

.disc-row:hover,
.disc-row.active {
  background: var(--ink-800);
  color: var(--chalk);
  box-shadow: inset 3px 0 0 var(--signal);
}

.disc-name {
  flex: 1;
}

.disc-count {
  font-family: var(--font-display);
  font-size: 1.15rem;
  font-weight: 800;
  color: var(--chalk-dim);
  font-variant-numeric: tabular-nums;
}

.widget-tg {
  background: var(--chalk);
  color: var(--ink-900);
  padding: 0 0 1.1rem;
}

.tg-head {
  display: flex;
  align-items: stretch;
  margin-bottom: 0.85rem;
}

.tg-tab {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 46px;
  background: var(--signal);
  color: #fff;
}

.tg-title {
  display: flex;
  align-items: center;
  padding: 0.75rem 1rem 0.6rem;
  font-family: var(--font-display);
  font-size: 1.45rem;
  font-weight: 800;
  text-transform: uppercase;
  line-height: 1;
}

.tg-desc {
  padding: 0 1.1rem;
  font-size: 0.88rem;
  line-height: 1.55;
  color: #3A4562;
  margin-bottom: 1rem;
}

.tg-btn {
  margin: 0 1.1rem;
  width: calc(100% - 2.2rem);
  background-image: linear-gradient(90deg, var(--ink-900) 0 50%, var(--signal) 50% 100%);
}

.tg-btn:hover {
  color: #fff;
}

/* ---------- MODAL ---------- */
.modal-overlay {
  position: fixed;
  inset: 0;
  z-index: 1000;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 1rem;
  background: rgba(var(--ink-rgb), 0.86);
  backdrop-filter: blur(4px);
}

.modal {
  width: 100%;
  max-width: 640px;
  max-height: calc(100vh - 2rem);
  overflow-y: auto;
  background: var(--ink-850);
  border: 1px solid var(--surface-border-hover);
  box-shadow: 0 30px 80px rgba(0, 0, 0, 0.5);
}

.modal-top {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  padding: 1.25rem 1.25rem 0 0;
}

.modal-plate {
  min-height: 42px;
}

.modal-plate .plate-tab {
  padding: 0 0.55rem;
}

.modal-disc-label {
  display: flex;
  align-items: center;
  padding: 0 0.5rem 0 0.85rem;
  font-family: var(--font-display);
  font-size: 1.35rem;
  font-weight: 800;
}

.btn-close {
  width: 40px;
  height: 40px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  color: var(--text-secondary);
  box-shadow: inset 0 0 0 1px var(--ink-600);
}

.btn-close:hover {
  color: var(--chalk);
  box-shadow: inset 0 0 0 1px var(--chalk-dim);
}

.modal-content {
  padding: 1.25rem 1.5rem 0.5rem;
}

.modal-heading {
  font-size: clamp(2.1rem, 6vw, 3rem);
  font-weight: 900;
  text-transform: uppercase;
  line-height: 0.92;
  color: var(--chalk);
  margin-bottom: 1.25rem;
}

.meta-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  border-top: 1px solid var(--surface-border);
  border-left: 1px solid var(--surface-border);
  margin-bottom: 1.25rem;
}

.meta-cell {
  padding: 0.75rem 0.9rem;
  border-right: 1px solid var(--surface-border);
  border-bottom: 1px solid var(--surface-border);
  display: flex;
  flex-direction: column;
  gap: 0.2rem;
}

.meta-k {
  font-size: 0.76rem;
  color: var(--text-muted);
}

.meta-v {
  font-size: 0.95rem;
  font-weight: 600;
  color: var(--chalk);
}

.meta-s {
  font-size: 0.8rem;
  font-weight: 600;
  color: var(--text-secondary);
}

.meta-s.text-red {
  color: var(--signal-hot);
}

.link-rulebook {
  display: flex;
  align-items: center;
  gap: 0.6rem;
  padding: 0.85rem 1rem;
  margin-bottom: 1.25rem;
  font-size: 0.92rem;
  font-weight: 600;
  color: var(--chalk);
  background: var(--ink-800);
  box-shadow: inset 3px 0 0 var(--signal);
}

.link-rulebook span {
  flex: 1;
}

.link-rulebook:hover {
  background: var(--ink-700);
}

.guide-title {
  font-family: var(--font-display);
  font-size: 1.4rem;
  font-weight: 800;
  text-transform: uppercase;
  color: var(--chalk);
  margin-bottom: 0.75rem;
}

.guide-steps {
  list-style: none;
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.step-item {
  display: flex;
  gap: 0.9rem;
  align-items: flex-start;
}

.step-num {
  font-family: var(--font-display);
  font-size: 2rem;
  font-weight: 900;
  line-height: 0.9;
  width: 1.4rem;
  color: transparent;
  -webkit-text-stroke: 1px var(--chalk-dim);
}

.step-desc {
  display: flex;
  flex-direction: column;
  gap: 0.1rem;
  font-size: 0.88rem;
  color: var(--text-secondary);
}

.step-desc strong {
  font-weight: 600;
  color: var(--chalk);
}

.modal-actions {
  position: sticky;
  bottom: 0;
  display: flex;
  justify-content: flex-end;
  gap: 0.6rem;
  padding: 1rem 1.5rem 1.25rem;
  margin-top: 1rem;
  background: var(--ink-850);
  border-top: 1px solid var(--surface-border);
}

.btn-disabled {
  display: inline-flex;
  align-items: center;
  min-height: 46px;
  padding: 0 1.25rem;
  font-weight: 600;
  color: var(--text-muted);
  background: var(--ink-800);
}

.modal-enter-active,
.modal-leave-active {
  transition: opacity 0.25s ease;
}

.modal-enter-active .modal,
.modal-leave-active .modal {
  transition: transform 0.35s var(--ease-out), clip-path 0.4s var(--ease-wipe);
}

.modal-enter-from,
.modal-leave-to {
  opacity: 0;
}

.modal-enter-from .modal {
  transform: translateY(16px);
  clip-path: inset(0 100% 0 0);
}

.modal-enter-to .modal {
  clip-path: inset(0 0 0 0);
}

/* ---------- RESPONSIVE ---------- */
@media (max-width: 1080px) {
  .layout-grid {
    grid-template-columns: 1fr;
  }

  .sidebar-column {
    position: static;
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .widget-tg {
    grid-column: 1 / -1;
  }

  .filter-bottom {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 760px) {
  .scoreboard {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }

  .score-cell {
    padding: 0.85rem 0.9rem;
  }

  .score-cell dd {
    font-size: 2.4rem;
  }

  .score-cell.score-text {
    grid-column: 1 / -1;
    border-top: 1px solid var(--surface-border);
  }

  .score-cell.score-text dd {
    padding-top: 0;
    font-size: 1.4rem;
  }

  .score-cell:nth-child(3) {
    border-right: 0;
  }

  .filter-top {
    flex-direction: column;
    padding: 0;
  }

  .status-tabs {
    overflow-x: auto;
  }

  .status-tab {
    flex: 1;
    white-space: nowrap;
    padding: 0.9rem 0.75rem;
  }

  .bar-right {
    padding: 0.75rem 0.75rem 0;
    justify-content: space-between;
  }

  .bar-right .select-wrap {
    flex: 1;
  }

  .bar-right .t-select {
    width: 100%;
  }

  .toggle-btn span {
    display: none;
  }

  .toggle-btn {
    width: 42px;
    justify-content: center;
  }

  /* Table becomes a stacked list on phones */
  .table-card {
    background: transparent;
    border: 0;
  }

  .esports-table {
    min-width: 0;
  }

  .esports-table thead {
    display: none;
  }

  .esports-table,
  .esports-table tbody {
    display: block;
  }

  .esports-table tbody tr {
    display: grid;
    grid-template-columns: 60px minmax(0, 1fr);
    gap: 0.6rem 0.9rem;
    padding: 0.9rem;
    margin-bottom: 0.6rem;
    background: var(--ink-850);
    border: 1px solid var(--surface-border);
  }

  .esports-table tbody tr:last-child {
    border-bottom: 1px solid var(--surface-border);
  }

  .esports-table td {
    padding: 0;
  }

  .col-date {
    grid-row: span 3;
    width: auto;
  }

  .col-name .event-title-wrap :deep(.game-logo-wrapper) {
    display: none;
  }

  .col-format,
  .col-status {
    display: block;
  }

  .col-action {
    grid-column: 1 / -1;
    width: auto;
    text-align: left;
  }

  .action-cell-btns {
    display: flex;
    width: 100%;
  }

  .action-cell-btns > * {
    flex: 1;
    justify-content: center;
    height: 42px;
  }

  .sidebar-column {
    grid-template-columns: 1fr;
  }

  .meta-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .modal-overlay {
    align-items: flex-end;
    padding: 0;
  }

  .modal {
    max-height: 92vh;
  }

  .modal-actions > * {
    flex: 1;
  }
}

@media (max-width: 420px) {
  .hero-cta-group > * {
    flex: 1 1 100%;
  }
}
</style>
