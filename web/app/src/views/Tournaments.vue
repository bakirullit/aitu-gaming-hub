<template>
  <div class="tournaments-page">
    <Navbar />

    <!-- HERO SECTION (Unified with Home.vue & About.vue) -->
    <section class="tournaments-hero">
      <div class="hero-bg-glow glow-red"></div>
      <div class="hero-bg-glow glow-blue"></div>
      <div class="hero-grid-pattern"></div>

      <div class="hero-container">
        <!-- Breadcrumb -->
        <nav class="hero-breadcrumb" aria-label="Breadcrumb">
          <router-link to="/" class="crumb-link">
            <svg viewBox="0 0 24 24" width="14" height="14" fill="currentColor">
              <path d="M10 20v-6h4v6h5v-8h3L12 3 2 12h3v8z"/>
            </svg>
            <span>Главная</span>
          </router-link>
          <span class="crumb-sep">/</span>
          <span class="crumb-curr">{{ pageHeadingTitle }}</span>
        </nav>

        <div class="hero-badge">
          <span class="badge-dot"></span>
          <span>ОФИЦИАЛЬНЫЙ КИБЕРСПОРТИВНЫЙ СЕЗОН AITU 2026</span>
        </div>

        <h1 class="hero-title">
          ТУРНИРЫ И <span class="title-gradient">КИБЕРСПОРТ</span>
        </h1>

        <p class="hero-description">
          Официальная соревновательная сцена Astana IT University. Студенческие чемпионаты, воскресные открытые лиги Open Sunday, факультетские батлы и LAN-плей-офф в университетском киберклубе.
        </p>

        <!-- STATS STRIP (matching Home.vue stats-strip) -->
        <div class="stats-strip">
          <div class="stat-card">
            <div class="stat-number">{{ stats.total_tournaments || total || 0 }}</div>
            <div class="stat-label">Всего соревнований</div>
          </div>
          <div class="stat-divider"></div>
          <div class="stat-card">
            <div class="stat-number stat-accent">{{ stats.upcoming_tournaments || 0 }}</div>
            <div class="stat-label">Предстоящие игры</div>
          </div>
          <div class="stat-divider"></div>
          <div class="stat-card">
            <div class="stat-number">{{ stats.active_disciplines || availableDisciplines.length }}</div>
            <div class="stat-label">Дисциплин в клубе</div>
          </div>
          <div class="stat-divider"></div>
          <div class="stat-card">
            <div class="stat-number stat-cyan">Fastcup & LAN</div>
            <div class="stat-label">Арена C.1.3 & Online</div>
          </div>
        </div>

        <!-- Hero Actions -->
        <div class="hero-cta-group">
          <a 
            :href="`https://t.me/${botUsername}`" 
            target="_blank" 
            rel="noopener noreferrer" 
            class="btn-primary-hero"
          >
            <svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor">
              <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm4.64 6.8c-.15 1.58-.8 5.42-1.13 7.19-.14.75-.42 1-.68 1.03-.58.05-1.02-.38-1.58-.75-.88-.58-1.38-.94-2.23-1.5-.99-.65-.35-1.01.22-1.59.15-.15 2.71-2.48 2.76-2.69a.2.2 0 00-.05-.18c-.06-.05-.14-.03-.21-.02-.09.02-1.49.95-4.22 2.79-.4.27-.76.41-1.08.4-.36-.01-1.04-.2-1.55-.37-.63-.2-1.12-.31-1.08-.66.02-.18.27-.36.75-.55 2.92-1.27 4.86-2.11 5.83-2.51 2.78-1.16 3.35-1.36 3.73-1.36.08 0 .27.02.39.12.1.08.13.19.14.27-.01.06.01.24 0 .38z"/>
            </svg>
            <span>Регистрация команды в боте</span>
          </a>
          <router-link to="/about" class="btn-ghost-hero">
            <span>Регламент клуба</span>
            <svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor">
              <path d="M5 12h14M12 5l7 7-7 7"/>
            </svg>
          </router-link>
        </div>
      </div>
    </section>

    <!-- MAIN PAGE CONTAINER -->
    <main class="page-container">
      <div class="content-wrapper">
        <!-- FILTER PANEL (Cyber-Glass Design) -->
        <section class="filter-panel">
          <div class="filter-top">
            <div class="filter-title-box">
              <span class="filter-title">Каталог соревнований</span>
              <div class="filter-chips">
                <button 
                  v-for="st in statusOptions" 
                  :key="st.key" 
                  :class="['filter-btn', { active: selectedStatus === st.key }]"
                  @click="selectStatus(st.key)"
                >
                  {{ st.label }}
                </button>
              </div>
            </div>

            <div class="filter-select-wrap">
              <select v-model="selectedDiscipline" @change="fetchTournaments" class="filter-select">
                <option value="ALL">Все дисциплины</option>
                <option v-for="d in availableDisciplines" :key="d.slug" :value="d.slug">
                  {{ d.name }}
                </option>
              </select>
            </div>
          </div>

          <!-- Popular Filters Row -->
          <div class="popular-row">
            <span class="popular-label">Дисциплины:</span>
            <div class="popular-chips">
              <button 
                :class="['popular-chip', { active: selectedDiscipline === 'ALL' }]"
                @click="selectDiscipline('ALL')"
              >
                <span>Все</span>
              </button>
              <button 
                v-for="disc in availableDisciplines" 
                :key="disc.slug"
                :class="['popular-chip', { active: selectedDiscipline === disc.slug }]"
                @click="selectDiscipline(disc.slug)"
              >
                <GameLogo :discipline="disc.slug" :size="16" />
                <span>{{ disc.name }}</span>
              </button>
            </div>
          </div>

          <!-- Search & View Bar -->
          <div class="search-bar-row">
            <div class="search-box">
              <svg class="search-svg" viewBox="0 0 20 20" width="16" height="16" fill="currentColor">
                <path fill-rule="evenodd" d="M8 4a4 4 0 100 8 4 4 0 000-8zM2 8a6 6 0 1110.89 3.476l4.817 4.817a1 1 0 01-1.414 1.414l-4.816-4.816A6 6 0 012 8z" clip-rule="evenodd"/>
              </svg>
              <input 
                v-model="searchQuery" 
                @input="onSearchInput"
                type="text" 
                placeholder="Поиск по названию или формату (CS2, 2v2, Single Elim)..." 
                class="search-field"
              />
              <button v-if="searchQuery" @click="searchQuery = ''; fetchTournaments()" class="clear-search">✕</button>
            </div>

            <div class="bar-right">
              <div class="sort-wrap">
                <span class="sort-lbl">Сортировка:</span>
                <select v-model="sortBy" class="sort-select">
                  <option value="date_asc">По дате (сначала ранние)</option>
                  <option value="date_desc">По дате (сначала свежие)</option>
                </select>
              </div>

              <div class="view-toggle">
                <button 
                  :class="['toggle-btn', { active: currentView === 'table' }]"
                  @click="currentView = 'table'"
                  title="Таблица"
                >
                  <svg viewBox="0 0 24 24" width="15" height="15" fill="currentColor">
                    <path d="M3 3h18v18H3V3zm16 4H5v2h14V7zm0 4H5v2h14v-2zm0 4H5v2h14v-2z"/>
                  </svg>
                  <span>Таблица</span>
                </button>
                <button 
                  :class="['toggle-btn', { active: currentView === 'grid' }]"
                  @click="currentView = 'grid'"
                  title="Карточки"
                >
                  <svg viewBox="0 0 24 24" width="15" height="15" fill="currentColor">
                    <path d="M3 3h8v8H3V3zm10 0h8v8h-8V3zM3 13h8v8H3v-8zm10 0h8v8h-8v-8z"/>
                  </svg>
                  <span>Карточки</span>
                </button>
              </div>
            </div>
          </div>
        </section>

        <!-- 2-COLUMN LAYOUT -->
        <div class="layout-grid">
          <!-- Main Content Column -->
          <div class="main-column">
            <!-- Loading State -->
            <div v-if="loading" class="state-container">
              <div class="red-spinner"></div>
              <span>Загрузка расписания турниров...</span>
            </div>

            <!-- Empty State -->
            <div v-else-if="filteredTournaments.length === 0" class="state-container">
              <div class="empty-icon-wrap">🎮</div>
              <h4>События не найдены</h4>
              <p>По выбранным критериям турниры отсутствуют.</p>
              <button @click="resetFilters" class="btn-reset">Сбросить фильтры</button>
            </div>

            <!-- TABLE VIEW (Glassmorphism Table) -->
            <div v-else-if="currentView === 'table'" class="table-card">
              <table class="esports-table">
                <thead>
                  <tr>
                    <th class="col-game">Игра</th>
                    <th class="col-name">Турнир</th>
                    <th class="col-format">Формат</th>
                    <th class="col-date">Дата</th>
                    <th class="col-status">Статус</th>
                    <th class="col-action text-right">Действие</th>
                  </tr>
                </thead>
                <tbody>
                  <tr 
                    v-for="t in sortedTournaments" 
                    :key="t.id"
                    :class="{ 'row-past': t.is_past }"
                  >
                    <td class="col-game">
                      <GameLogo :discipline="t.discipline" :size="26" />
                    </td>
                    <td class="col-name">
                      <div class="event-title-wrap">
                        <div class="title-with-badge">
                          <span class="event-title" @click="openModal(t)">{{ t.title }}</span>
                          <router-link v-if="isOpenSunday(t)" to="/tournaments/cs2-2v2" class="badge-mini-hub">
                            Hub ↗
                          </router-link>
                        </div>
                        <span class="event-sub">
                          {{ t.discipline }} • Организатор: {{ t.creator_name || 'AITU Esports' }}
                        </span>
                      </div>
                    </td>
                    <td class="col-format">
                      <span class="format-badge">{{ t.format_label }}</span>
                    </td>
                    <td class="col-date">
                      <div class="date-val">{{ formatDate(t.booking_date) }}</div>
                      <span class="date-rel" :class="getDaysClass(t.days_until)">
                        {{ formatDaysUntil(t.days_until) }}
                      </span>
                    </td>
                    <td class="col-status">
                      <div class="status-wrap" :class="t.is_past ? 'status-past' : 'status-live'">
                        <span class="status-indicator-dot" :class="t.is_past ? 'dot-past' : 'dot-live'"></span>
                        <span class="status-label">{{ formatStatus(t) }}</span>
                      </div>
                    </td>
                    <td class="col-action text-right">
                      <div class="action-cell-btns">
                        <router-link 
                          v-if="isOpenSunday(t)" 
                          to="/tournaments/cs2-2v2" 
                          class="btn-subtle text-amber" 
                          title="Tournament Hub"
                        >
                          Hub ↗
                        </router-link>
                        <button @click="openModal(t)" class="btn-subtle" title="Детали">
                          Детали
                        </button>
                        <a 
                          v-if="!t.is_past"
                          :href="t.bot_registration_url" 
                          target="_blank" 
                          rel="noopener noreferrer" 
                          class="btn-row-register"
                        >
                          Регистрация ↗
                        </a>
                        <span v-else class="btn-row-register disabled">
                          Завершен
                        </span>
                      </div>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>

            <!-- CARDS VIEW (Glassmorphism Cards Grid) -->
            <div v-else-if="currentView === 'grid'" class="cards-grid">
              <article 
                v-for="t in sortedTournaments" 
                :key="t.id"
                class="event-card"
                :class="{ 'card-past': t.is_past }"
              >
                <div class="event-card-top">
                  <div class="card-game-info">
                    <GameLogo :discipline="t.discipline" :size="30" />
                    <div>
                      <span class="card-disc-name">{{ t.discipline }}</span>
                      <span class="card-host">{{ t.creator_name || 'AITU Esports' }}</span>
                    </div>
                  </div>
                  <div class="status-wrap" :class="t.is_past ? 'status-past' : 'status-live'">
                    <span class="status-indicator-dot" :class="t.is_past ? 'dot-past' : 'dot-live'"></span>
                    <span class="status-label">{{ formatStatus(t) }}</span>
                  </div>
                </div>

                <h3 class="event-card-title" @click="openModal(t)">{{ t.title }}</h3>

                <div class="event-card-meta">
                  <div class="meta-row">
                    <span class="m-label">Формат:</span>
                    <span class="m-val">{{ t.format_label }}</span>
                  </div>
                  <div class="meta-row">
                    <span class="m-label">Дата:</span>
                    <span class="m-val">{{ formatDate(t.booking_date) }}</span>
                  </div>
                </div>

                <div class="event-card-footer">
                  <router-link 
                    v-if="isOpenSunday(t)" 
                    to="/tournaments/cs2-2v2" 
                    class="badge-mini-hub"
                  >
                    Hub ↗
                  </router-link>
                  <button @click="openModal(t)" class="btn-card-details">
                    Подробнее
                  </button>
                  <a 
                    v-if="!t.is_past"
                    :href="t.bot_registration_url" 
                    target="_blank" 
                    rel="noopener noreferrer" 
                    class="btn-card-register"
                  >
                    Регистрация ↗
                  </a>
                  <span v-else class="btn-card-register disabled">
                    Завершен
                  </span>
                </div>
              </article>
            </div>
          </div>

          <!-- SIDEBAR WIDGETS COLUMN -->
          <aside class="sidebar-column">
            <!-- Featured Events Widget -->
            <div class="widget-box">
              <div class="widget-header">
                <span class="live-dot-pulse"></span>
                <h3 class="widget-title">Избранные турниры</h3>
              </div>

              <div v-if="featuredTournaments.length === 0" class="widget-empty">
                <span>В данный момент нет активных предстоящих турниров.</span>
              </div>

              <div v-else class="widget-list">
                <div 
                  v-for="t in featuredTournaments" 
                  :key="t.id"
                  class="featured-item"
                >
                  <div class="featured-top">
                    <GameLogo :discipline="t.discipline" :size="20" />
                    <span class="featured-disc">{{ t.discipline }}</span>
                    <span class="featured-date">{{ formatDate(t.booking_date) }}</span>
                  </div>
                  <div class="featured-title" @click="openModal(t)">{{ t.title }}</div>
                  <div class="featured-footer">
                    <span class="format-mini">{{ t.format_label }}</span>
                    <a 
                      :href="t.bot_registration_url" 
                      target="_blank" 
                      rel="noopener noreferrer" 
                      class="btn-mini-register"
                    >
                      Регистрация ↗
                    </a>
                  </div>
                </div>
              </div>
            </div>

            <!-- Official Disciplines Widget -->
            <div class="widget-box">
              <div class="widget-header">
                <h3 class="widget-title">Дисциплины клуба</h3>
              </div>

              <div class="disc-directory">
                <div 
                  v-for="d in availableDisciplines" 
                  :key="d.slug"
                  class="disc-row"
                  @click="selectDiscipline(d.slug)"
                >
                  <div class="disc-left">
                    <GameLogo :discipline="d.slug" :size="20" />
                    <span class="disc-name">{{ d.name }}</span>
                  </div>
                  <span class="disc-count">{{ countByDiscipline(d.slug) }}</span>
                </div>
              </div>
            </div>

            <!-- Telegram Bot Info Widget -->
            <div class="widget-box widget-tg">
              <div class="tg-widget-content">
                <div class="tg-icon-circle">
                  <svg viewBox="0 0 24 24" width="22" height="22" fill="currentColor">
                    <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm4.64 6.8c-.15 1.58-.8 5.42-1.13 7.19-.14.75-.42 1-.68 1.03-.58.05-1.02-.38-1.58-.75-.88-.58-1.38-.94-2.23-1.5-.99-.65-.35-1.01.22-1.59.15-.15 2.71-2.48 2.76-2.69a.2.2 0 00-.05-.18c-.06-.05-.14-.03-.21-.02-.09.02-1.49.95-4.22 2.79-.4.27-.76.41-1.08.4-.36-.01-1.04-.2-1.55-.37-.63-.2-1.12-.31-1.08-.66.02-.18.27-.36.75-.55 2.92-1.27 4.86-2.11 5.83-2.51 2.78-1.16 3.35-1.36 3.73-1.36.08 0 .27.02.39.12.1.08.13.19.14.27-.01.06.01.24 0 .38z"/>
                  </svg>
                </div>
                <h4 class="tg-title">Официальный Telegram Бот</h4>
                <p class="tg-desc">
                  Регистрируй команды, подтверждай штрихкод AITU и отслеживай статус матчей прямо в мессенджере.
                </p>
                <a 
                  :href="`https://t.me/${botUsername}`" 
                  target="_blank" 
                  rel="noopener noreferrer" 
                  class="btn-widget-tg"
                >
                  Перейти в бота ↗
                </a>
              </div>
            </div>
          </aside>
        </div>
      </div>
    </main>

    <!-- MODAL DIALOG -->
    <transition name="fade">
      <div v-if="activeModalTournament" class="modal-overlay" @click.self="closeModal">
        <div class="modal" :class="{ 'modal-wide': isOpenSunday(activeModalTournament) }">
          <div class="modal-top">
            <div class="modal-game-info">
              <GameLogo :discipline="activeModalTournament.discipline" :size="28" />
              <span class="modal-disc-label">{{ activeModalTournament.discipline }}</span>
              <span v-if="isOpenSunday(activeModalTournament)" class="modal-mode-badge">Wingman 2v2</span>
            </div>
            <button @click="closeModal" class="btn-close">✕</button>
          </div>

          <!-- Specialized view for Open Sunday Tournament CS2 2v2 -->
          <div v-if="isOpenSunday(activeModalTournament)" class="modal-content modal-special-content">
            <div class="modal-special-header">
              <h2 class="modal-heading">{{ activeModalTournament.title }}</h2>
              <p class="modal-sub-head">Fastcup (Astana) • AITU Gaming Club</p>

              <!-- Stage Indicator Badges -->
              <div class="modal-stage-badges">
                <div v-if="activeModalTournament.is_past" class="stage-chip chip-completed">
                  <span class="trophy-icon">🏆</span>
                  <span>Турнир завершен • Результаты и сетка зафиксированы</span>
                </div>
                <template v-else>
                  <div class="stage-chip chip-live">
                    <span class="pulse-emerald"></span>
                    <span>Сегодня: Онлайн-квалификация (до топ-8)</span>
                  </div>
                  <div class="stage-chip chip-lan">
                    <span class="lan-icon">🏢</span>
                    <span>Завтра: Оффлайн-финал (Top 8 LAN @ C.1.3.267P)</span>
                  </div>
                </template>
              </div>
            </div>

            <!-- Schedule / Timeline Module -->
            <div class="modal-block">
              <h4 class="block-title">Расписание этапов</h4>
              <div class="modal-timeline-cards">
                <div class="modal-stage-box" :class="{ 'active-box': !activeModalTournament.is_past }">
                  <div class="box-head">
                    <span class="day-num">1</span>
                    <div>
                      <strong>Этап 1: Online Stage {{ activeModalTournament.is_past ? '(Завершен)' : '(Сегодня)' }}</strong>
                      <span class="box-sub">Fastcup • Single Elimination BO1</span>
                    </div>
                  </div>
                  <ul class="box-points">
                    <li><strong>Цель:</strong> Выход в топ-8.</li>
                    <li><strong>Сетка:</strong> {{ activeModalTournament.is_past ? 'Завершена после стадии 1/16.' : 'Останавливается после стадии 1/16 (1/64, 1/32, 1/16).' }}</li>
                    <li><strong>Локация:</strong> Онлайн / Дискорд AITU Gaming / Fastcup.</li>
                  </ul>
                </div>

                <div class="modal-stage-box lan-box">
                  <div class="box-head">
                    <span class="day-num lan-num">2</span>
                    <div>
                      <strong>Этап 2: Offline Playoffs {{ activeModalTournament.is_past ? '(Завершен)' : '(Завтра)' }}</strong>
                      <span class="box-sub">Esport Club (кабинет C.1.3.267P)</span>
                    </div>
                  </div>
                  <ul class="box-points">
                    <li><strong>Участники:</strong> 8 команд-победителей онлайн-этапа.</li>
                    <li><strong>Формат:</strong> 1/4 финала и 1/2 финала — BO1; Grand Final — BO3.</li>
                    <li><strong>Оборудование:</strong> ПК клуба с предоставленных организаторами аккаунтов.</li>
                  </ul>
                </div>
              </div>
            </div>

            <!-- Bracket Section -->
            <div class="modal-block">
              <div class="block-title-row">
                <h4 class="block-title">Challonge Сетка Турнира</h4>
                <a href="https://challonge.com/aitu_gaming" target="_blank" rel="noopener noreferrer" class="link-ext">
                  Открыть на Challonge.com ↗
                </a>
              </div>
              <div class="modal-iframe-wrap">
                <iframe 
                  src="https://challonge.com/aitu_gaming/module" 
                  width="100%" 
                  height="500" 
                  frameborder="0" 
                  scrolling="auto" 
                  allowtransparency="true" 
                  class="rounded-xl border border-zinc-800 shadow-2xl bg-zinc-950 modal-challonge-frame"
                ></iframe>
              </div>
              <!-- Notice banner under bracket -->
              <div class="bracket-notice-banner modal-notice">
                <div class="notice-icon-box">
                  <svg viewBox="0 0 20 20" width="18" height="18" fill="currentColor">
                    <path fill-rule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z" clip-rule="evenodd" />
                  </svg>
                </div>
                <div class="notice-text">
                  <strong v-if="!activeModalTournament.is_past">Важное уведомление:</strong>
                  <strong v-else>Итоги турнира:</strong>
                  <span v-if="!activeModalTournament.is_past">
                    Команды, прошедшие в 1/4 финала (топ-8), завершают матчи на сегодня и получают инвайт на оффлайн-этап в C.1.3.267P на завтра.
                  </span>
                  <span v-else>
                    Турнир успешно завершен. Результаты матчей и сетка зафиксированы в модуле Challonge выше.
                  </span>
                </div>
              </div>
            </div>

            <!-- Regulations Section -->
            <div class="modal-block">
              <h4 class="block-title">Регламент соревнований (Пункт 1.1)</h4>
              <div class="modal-rules-box">
                <p class="rule-quote">
                  «1.1. Турнир состоит из двух этапов: квалификационный этап проходит в онлайн-формате на платформе Fastcup до определения 8 лучших команд. Финальный этап (топ-8) проводится в offline-формате в кабинете C.1.3.267P Esport Club».
                </p>
                <p class="rule-quote sub-quote">
                  «1.1.5. Для онлайн-этапа игроки подключаются со своих устройств через Fastcup (серверы Астана). На оффлайн-этапе матчи проводятся на ПК клуба с предоставленных организаторами аккаунтов».
                </p>
              </div>
            </div>
          </div>

          <!-- Standard view for other tournaments -->
          <div v-else class="modal-content">
            <h2 class="modal-heading">{{ activeModalTournament.title }}</h2>

            <div class="meta-grid">
              <div class="meta-cell">
                <span class="meta-k">Дата проведения</span>
                <span class="meta-v">{{ formatDate(activeModalTournament.booking_date) }}</span>
                <span class="meta-s" :class="getDaysClass(activeModalTournament.days_until)">
                  {{ formatDaysUntil(activeModalTournament.days_until) }}
                </span>
              </div>
              <div class="meta-cell">
                <span class="meta-k">Дисциплина</span>
                <span class="meta-v">{{ activeModalTournament.discipline }}</span>
              </div>
              <div class="meta-cell">
                <span class="meta-k">Формат</span>
                <span class="meta-v">{{ activeModalTournament.format_label }}</span>
              </div>
              <div class="meta-cell">
                <span class="meta-k">Статус</span>
                <span class="meta-v">{{ formatStatus(activeModalTournament) }}</span>
              </div>
              <div class="meta-cell">
                <span class="meta-k">Организатор</span>
                <span class="meta-v">{{ activeModalTournament.creator_name || 'AITU Esports' }}</span>
              </div>
              <div class="meta-cell">
                <span class="meta-k">Локация</span>
                <span class="meta-v">{{ getLocationFromFormat(activeModalTournament.event_format) }}</span>
              </div>
            </div>

            <div v-if="activeModalTournament.rulebook_url" class="rule-link-row">
              <a 
                :href="activeModalTournament.rulebook_url" 
                target="_blank" 
                rel="noopener noreferrer" 
                class="link-rulebook"
              >
                📄 Скачать регламент соревнований (PDF / Docs) ↗
              </a>
            </div>

            <div class="registration-guide">
              <h4 class="guide-title">Как принять участие</h4>
              <div class="guide-steps">
                <div class="step-item">
                  <span class="step-num">1</span>
                  <div class="step-desc">
                    <strong>Перейдите в Telegram Бот</strong>
                    <span>Запустите официального бота AITU Gaming Club.</span>
                  </div>
                </div>
                <div class="step-item">
                  <span class="step-num">2</span>
                  <div class="step-desc">
                    <strong>Пройдите валидацию</strong>
                    <span>Подтвердите статус студента Astana IT University.</span>
                  </div>
                </div>
                <div class="step-item">
                  <span class="step-num">3</span>
                  <div class="step-desc">
                    <strong>Зарегистрируйте состав</strong>
                    <span>Укажите никнеймы игроков и контакт капитана.</span>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <div class="modal-actions">
            <button @click="closeModal" class="btn-subtle">Закрыть</button>
            <router-link 
              v-if="isOpenSunday(activeModalTournament)" 
              to="/tournaments/cs2-2v2" 
              class="btn-modal-hub"
            >
              Страница хаба ↗
            </router-link>
            <a 
              v-if="!activeModalTournament.is_past"
              :href="activeModalTournament.bot_registration_url" 
              target="_blank" 
              rel="noopener noreferrer" 
              class="btn-modal-register"
            >
              Регистрация в Telegram Боте ↗
            </a>
            <span v-else class="btn-modal-register disabled">
              Турнир завершен
            </span>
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

const isOpenSunday = (t) => {
  if (!t) return false
  return Boolean(t.title && t.title.toLowerCase().includes('open sunday'))
}

const goToCs2Hub = () => {
  router.push('/tournaments/cs2-2v2')
}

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

onMounted(() => {
  fetchTournaments()
})
</script>

<style scoped>
.tournaments-page {
  min-height: 100vh;
  background-color: #0a0d14;
  color: #f8fafc;
  display: flex;
  flex-direction: column;
}

/* HERO SECTION (Matches Home.vue & About.vue) */
.tournaments-hero {
  position: relative;
  overflow: hidden;
  padding: 80px 24px 60px;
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
  width: 520px;
  height: 520px;
  background: #ef4444;
  top: -160px;
  left: 15%;
}

.glow-blue {
  width: 480px;
  height: 480px;
  background: #6366f1;
  top: 60px;
  right: 12%;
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

/* Breadcrumb */
.hero-breadcrumb {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
  color: #64748b;
  margin-bottom: 20px;
  background: rgba(255, 255, 255, 0.03);
  border: 1px solid rgba(255, 255, 255, 0.06);
  padding: 5px 14px;
  border-radius: 20px;
}

.crumb-link {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  color: #94a3b8;
  transition: color 0.15s ease;
}

.crumb-link:hover {
  color: #f8fafc;
}

.crumb-sep {
  opacity: 0.4;
}

.crumb-curr {
  color: #ef4444;
  font-weight: 600;
}

/* Hero Badge */
.hero-badge {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  background: rgba(239, 68, 68, 0.1);
  border: 1px solid rgba(239, 68, 68, 0.3);
  padding: 6px 14px;
  border-radius: 30px;
  font-size: 12.5px;
  font-weight: 700;
  color: #f87171;
  letter-spacing: 0.04em;
  margin-bottom: 20px;
  box-shadow: 0 0 20px rgba(239, 68, 68, 0.15);
}

.badge-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: #ef4444;
  box-shadow: 0 0 8px #ef4444;
  animation: pulse-dot 1.8s infinite;
}

@keyframes pulse-dot {
  0% { transform: scale(1); opacity: 0.8; }
  50% { transform: scale(2.2); opacity: 0; }
  100% { transform: scale(1); opacity: 0.8; }
}

.hero-title {
  font-size: 52px;
  font-weight: 900;
  line-height: 1.1;
  letter-spacing: -1.5px;
  margin-bottom: 18px;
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
  font-size: 17px;
  line-height: 1.65;
  color: #94a3b8;
  max-width: 740px;
  margin-bottom: 36px;
}

/* Stats Strip (Matches Home.vue) */
.stats-strip {
  display: flex;
  align-items: center;
  justify-content: space-around;
  background: rgba(16, 20, 31, 0.8);
  border: 1px solid rgba(255, 255, 255, 0.08);
  backdrop-filter: blur(20px);
  border-radius: 20px;
  padding: 22px 32px;
  width: 100%;
  max-width: 960px;
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.4);
  margin-bottom: 34px;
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

.stat-accent {
  color: #f87171;
}

.stat-cyan {
  color: #38bdf8;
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

/* Hero CTA Group */
.hero-cta-group {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 16px;
  flex-wrap: wrap;
}

.btn-primary-hero {
  display: flex;
  align-items: center;
  gap: 10px;
  background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
  color: #ffffff;
  padding: 13px 26px;
  border-radius: 12px;
  font-size: 14.5px;
  font-weight: 700;
  text-decoration: none;
  box-shadow: 0 4px 25px rgba(239, 68, 68, 0.4);
  transition: all 0.2s ease;
}

.btn-primary-hero:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 30px rgba(239, 68, 68, 0.55);
}

.btn-ghost-hero {
  display: flex;
  align-items: center;
  gap: 8px;
  background: rgba(255, 255, 255, 0.06);
  color: #e2e8f0;
  border: 1px solid rgba(255, 255, 255, 0.1);
  padding: 13px 22px;
  border-radius: 12px;
  font-size: 14.5px;
  font-weight: 600;
  text-decoration: none;
  transition: all 0.2s ease;
}

.btn-ghost-hero:hover {
  background: rgba(255, 255, 255, 0.12);
  color: #ffffff;
}

/* MAIN PAGE CONTAINER */
.page-container {
  max-width: 1280px;
  margin: 0 auto;
  width: 100%;
  padding: 40px 24px 80px;
  flex: 1;
}

.content-wrapper {
  display: flex;
  flex-direction: column;
  gap: 32px;
}

/* FILTER PANEL */
.filter-panel {
  background: rgba(16, 20, 31, 0.75);
  border: 1px solid rgba(255, 255, 255, 0.08);
  backdrop-filter: blur(20px);
  border-radius: 20px;
  padding: 24px;
  display: flex;
  flex-direction: column;
  gap: 18px;
  box-shadow: 0 16px 40px rgba(0, 0, 0, 0.35);
}

.filter-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 16px;
}

.filter-title-box {
  display: flex;
  align-items: center;
  gap: 16px;
  flex-wrap: wrap;
}

.filter-title {
  font-size: 18px;
  font-weight: 800;
  color: #ffffff;
  letter-spacing: -0.01em;
}

.filter-chips {
  display: flex;
  gap: 6px;
  background: rgba(0, 0, 0, 0.3);
  padding: 4px;
  border-radius: 12px;
  border: 1px solid rgba(255, 255, 255, 0.06);
}

.filter-btn {
  font-size: 13px;
  font-weight: 600;
  color: #94a3b8;
  padding: 6px 14px;
  border-radius: 8px;
  transition: all 0.15s ease;
}

.filter-btn:hover {
  color: #ffffff;
}

.filter-btn.active {
  background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
  color: #ffffff;
  box-shadow: 0 4px 14px rgba(239, 68, 68, 0.35);
}

.filter-select-wrap {
  min-width: 200px;
}

.filter-select {
  width: 100%;
  background: rgba(0, 0, 0, 0.3);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 10px;
  color: #f8fafc;
  padding: 8px 14px;
  font-size: 13.5px;
  cursor: pointer;
  transition: border-color 0.15s;
}

.filter-select:focus {
  border-color: #ef4444;
}

.filter-select option {
  background: #10141f;
  color: #fff;
}

/* Popular Games Chips */
.popular-row {
  display: flex;
  align-items: center;
  gap: 12px;
  padding-top: 14px;
  border-top: 1px solid rgba(255, 255, 255, 0.05);
  flex-wrap: wrap;
}

.popular-label {
  font-size: 12px;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: #64748b;
  font-weight: 700;
}

.popular-chips {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}

.popular-chip {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  background: rgba(255, 255, 255, 0.04);
  border: 1px solid rgba(255, 255, 255, 0.08);
  padding: 5px 12px;
  border-radius: 9999px;
  font-size: 12.5px;
  font-weight: 600;
  color: #94a3b8;
  transition: all 0.15s ease;
}

.popular-chip:hover {
  color: #fff;
  border-color: rgba(255, 255, 255, 0.2);
  background: rgba(255, 255, 255, 0.08);
}

.popular-chip.active {
  background: rgba(239, 68, 68, 0.15);
  border-color: rgba(239, 68, 68, 0.45);
  color: #f87171;
  box-shadow: 0 0 14px rgba(239, 68, 68, 0.2);
}

/* Search Bar Row */
.search-bar-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  flex-wrap: wrap;
  padding-top: 12px;
  border-top: 1px solid rgba(255, 255, 255, 0.05);
}

.search-box {
  flex: 1;
  min-width: 260px;
  position: relative;
  display: flex;
  align-items: center;
}

.search-svg {
  position: absolute;
  left: 14px;
  color: #64748b;
  pointer-events: none;
}

.search-field {
  width: 100%;
  background: rgba(0, 0, 0, 0.35);
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: 10px;
  padding: 9px 38px 9px 40px;
  font-size: 13.5px;
  color: #fff;
  transition: all 0.15s ease;
}

.search-field:focus {
  border-color: #ef4444;
  box-shadow: 0 0 15px rgba(239, 68, 68, 0.2);
}

.clear-search {
  position: absolute;
  right: 12px;
  color: #94a3b8;
  font-size: 13px;
  padding: 4px;
}

.clear-search:hover {
  color: #fff;
}

.bar-right {
  display: flex;
  align-items: center;
  gap: 14px;
}

.sort-wrap {
  display: flex;
  align-items: center;
  gap: 8px;
}

.sort-lbl {
  font-size: 12px;
  color: #64748b;
  font-weight: 600;
  text-transform: uppercase;
}

.sort-select {
  background: rgba(0, 0, 0, 0.3);
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: 8px;
  color: #cbd5e1;
  padding: 6px 12px;
  font-size: 12.5px;
}

.sort-select option {
  background: #10141f;
  color: #fff;
}

.view-toggle {
  display: flex;
  background: rgba(0, 0, 0, 0.35);
  padding: 3px;
  border-radius: 10px;
  border: 1px solid rgba(255, 255, 255, 0.06);
}

.toggle-btn {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 5px 12px;
  border-radius: 7px;
  font-size: 12.5px;
  font-weight: 600;
  color: #64748b;
  transition: all 0.15s;
}

.toggle-btn:hover {
  color: #fff;
}

.toggle-btn.active {
  background: rgba(255, 255, 255, 0.1);
  color: #fff;
}

/* 2-COLUMN LAYOUT */
.layout-grid {
  display: grid;
  grid-template-columns: 1fr 340px;
  gap: 28px;
  align-items: start;
}

.main-column {
  min-width: 0;
}

/* State Containers */
.state-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 60px 20px;
  background: rgba(16, 20, 31, 0.6);
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: 18px;
  text-align: center;
  gap: 12px;
}

.empty-icon-wrap {
  font-size: 38px;
  margin-bottom: 4px;
}

.state-container h4 {
  font-size: 18px;
  font-weight: 700;
  color: #fff;
}

.state-container p {
  font-size: 14px;
  color: #94a3b8;
  max-width: 400px;
}

.red-spinner {
  width: 32px;
  height: 32px;
  border: 3px solid rgba(239, 68, 68, 0.2);
  border-top-color: #ef4444;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.btn-reset {
  background: rgba(239, 68, 68, 0.15);
  color: #f87171;
  border: 1px solid rgba(239, 68, 68, 0.35);
  padding: 8px 18px;
  border-radius: 8px;
  font-size: 13px;
  font-weight: 600;
  margin-top: 8px;
  transition: all 0.15s;
}

.btn-reset:hover {
  background: rgba(239, 68, 68, 0.25);
  color: #fff;
}

/* TABLE VIEW */
.table-card {
  background: rgba(16, 20, 31, 0.7);
  border: 1px solid rgba(255, 255, 255, 0.08);
  backdrop-filter: blur(16px);
  border-radius: 18px;
  overflow: hidden;
  box-shadow: 0 16px 36px rgba(0, 0, 0, 0.3);
}

.esports-table {
  width: 100%;
  border-collapse: collapse;
  text-align: left;
}

.esports-table thead tr {
  background: rgba(10, 13, 20, 0.85);
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
}

.esports-table th {
  padding: 14px 18px;
  font-size: 11.5px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: #94a3b8;
}

.esports-table tbody tr {
  border-bottom: 1px solid rgba(255, 255, 255, 0.04);
  transition: background 0.15s ease;
}

.esports-table tbody tr:last-child {
  border-bottom: none;
}

.esports-table tbody tr:hover {
  background: rgba(255, 255, 255, 0.03);
}

.row-past {
  opacity: 0.82;
}

.esports-table td {
  padding: 16px 18px;
  vertical-align: middle;
}

.col-game {
  width: 60px;
}

.event-title-wrap {
  display: flex;
  flex-direction: column;
  gap: 3px;
}

.title-with-badge {
  display: flex;
  align-items: center;
  gap: 8px;
}

.event-title {
  font-size: 15px;
  font-weight: 700;
  color: #ffffff;
  cursor: pointer;
  transition: color 0.15s ease;
}

.event-title:hover {
  color: #f87171;
}

.badge-mini-hub {
  font-size: 11px;
  font-weight: 700;
  color: #fbbf24;
  background: rgba(245, 158, 11, 0.15);
  border: 1px solid rgba(245, 158, 11, 0.35);
  padding: 2px 7px;
  border-radius: 5px;
  text-decoration: none;
  transition: all 0.15s;
}

.badge-mini-hub:hover {
  background: rgba(245, 158, 11, 0.25);
  color: #fff;
}

.event-sub {
  font-size: 12px;
  color: #64748b;
}

.format-badge {
  display: inline-block;
  font-size: 12px;
  font-weight: 600;
  color: #cbd5e1;
  background: rgba(255, 255, 255, 0.04);
  border: 1px solid rgba(255, 255, 255, 0.08);
  padding: 4px 10px;
  border-radius: 6px;
  white-space: nowrap;
}

.date-val {
  font-size: 13.5px;
  font-weight: 600;
  color: #f1f5f9;
}

.date-rel {
  font-size: 11.5px;
  display: block;
  margin-top: 2px;
}

.text-muted { color: #64748b; }
.text-red { color: #f87171; font-weight: 600; }

.status-wrap {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  padding: 4px 10px;
  border-radius: 8px;
  font-size: 12px;
  font-weight: 600;
  white-space: nowrap;
}

.status-live {
  background: rgba(16, 185, 129, 0.12);
  border: 1px solid rgba(16, 185, 129, 0.35);
  color: #34d399;
}

.status-past {
  background: rgba(148, 163, 184, 0.1);
  border: 1px solid rgba(148, 163, 184, 0.2);
  color: #94a3b8;
}

.status-indicator-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
}

.dot-live {
  background: #10b981;
  box-shadow: 0 0 8px #10b981;
}

.dot-past {
  background: #64748b;
}

.action-cell-btns {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 8px;
}

.btn-subtle {
  font-size: 12.5px;
  font-weight: 600;
  color: #cbd5e1;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  padding: 6px 12px;
  border-radius: 8px;
  transition: all 0.15s ease;
}

.btn-subtle:hover {
  background: rgba(255, 255, 255, 0.1);
  color: #fff;
  border-color: rgba(255, 255, 255, 0.2);
}

.text-amber {
  color: #fbbf24 !important;
  border-color: rgba(245, 158, 11, 0.35) !important;
  background: rgba(245, 158, 11, 0.1) !important;
}

.text-amber:hover {
  background: rgba(245, 158, 11, 0.2) !important;
  color: #fff !important;
}

.btn-row-register {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
  color: #ffffff;
  font-size: 12.5px;
  font-weight: 700;
  padding: 6px 14px;
  border-radius: 8px;
  text-decoration: none;
  box-shadow: 0 4px 12px rgba(239, 68, 68, 0.3);
  transition: all 0.15s ease;
}

.btn-row-register:hover:not(.disabled) {
  transform: translateY(-1px);
  box-shadow: 0 6px 18px rgba(239, 68, 68, 0.45);
}

.btn-row-register.disabled {
  background: rgba(255, 255, 255, 0.05);
  color: #64748b;
  box-shadow: none;
  border: 1px solid rgba(255, 255, 255, 0.06);
  cursor: default;
}

/* CARDS VIEW */
.cards-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(310px, 1fr));
  gap: 18px;
}

.event-card {
  background: rgba(16, 20, 31, 0.7);
  border: 1px solid rgba(255, 255, 255, 0.08);
  backdrop-filter: blur(16px);
  border-radius: 16px;
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 14px;
  box-shadow: 0 12px 28px rgba(0, 0, 0, 0.25);
  transition: all 0.2s ease;
}

.event-card:hover {
  transform: translateY(-3px);
  border-color: rgba(239, 68, 68, 0.35);
  box-shadow: 0 16px 36px rgba(0, 0, 0, 0.4);
}

.card-past {
  opacity: 0.82;
}

.event-card-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.card-game-info {
  display: flex;
  align-items: center;
  gap: 10px;
}

.card-disc-name {
  font-size: 14px;
  font-weight: 700;
  color: #fff;
  display: block;
}

.card-host {
  font-size: 11.5px;
  color: #64748b;
  display: block;
}

.event-card-title {
  font-size: 16px;
  font-weight: 800;
  color: #ffffff;
  cursor: pointer;
  line-height: 1.35;
  transition: color 0.15s;
}

.event-card-title:hover {
  color: #f87171;
}

.event-card-meta {
  display: flex;
  flex-direction: column;
  gap: 6px;
  background: rgba(0, 0, 0, 0.25);
  border: 1px solid rgba(255, 255, 255, 0.05);
  padding: 10px 12px;
  border-radius: 10px;
  font-size: 12.5px;
}

.meta-row {
  display: flex;
  justify-content: space-between;
}

.m-label {
  color: #64748b;
  font-weight: 600;
}

.m-val {
  color: #e2e8f0;
  font-weight: 600;
}

.event-card-footer {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: auto;
  padding-top: 6px;
}

.btn-card-details {
  flex: 1;
  background: rgba(255, 255, 255, 0.06);
  border: 1px solid rgba(255, 255, 255, 0.1);
  color: #cbd5e1;
  padding: 8px 12px;
  border-radius: 8px;
  font-size: 12.5px;
  font-weight: 600;
  transition: all 0.15s;
  text-align: center;
}

.btn-card-details:hover {
  background: rgba(255, 255, 255, 0.12);
  color: #fff;
}

.btn-card-register {
  background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
  color: #ffffff;
  padding: 8px 14px;
  border-radius: 8px;
  font-size: 12.5px;
  font-weight: 700;
  text-decoration: none;
  box-shadow: 0 4px 12px rgba(239, 68, 68, 0.3);
  transition: all 0.15s ease;
  white-space: nowrap;
}

.btn-card-register:hover:not(.disabled) {
  transform: translateY(-1px);
}

.btn-card-register.disabled {
  background: rgba(255, 255, 255, 0.05);
  color: #64748b;
  box-shadow: none;
  border: 1px solid rgba(255, 255, 255, 0.06);
}

/* SIDEBAR WIDGETS */
.sidebar-column {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.widget-box {
  background: rgba(16, 20, 31, 0.7);
  border: 1px solid rgba(255, 255, 255, 0.08);
  backdrop-filter: blur(16px);
  border-radius: 18px;
  padding: 20px;
  box-shadow: 0 12px 28px rgba(0, 0, 0, 0.25);
}

.widget-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 16px;
  padding-bottom: 12px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.06);
}

.widget-title {
  font-size: 15px;
  font-weight: 800;
  color: #ffffff;
}

.live-dot-pulse {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #ef4444;
  box-shadow: 0 0 10px #ef4444;
  animation: pulse-dot 1.8s infinite;
}

.widget-empty {
  font-size: 13px;
  color: #64748b;
  text-align: center;
  padding: 20px 0;
}

.widget-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.featured-item {
  background: rgba(0, 0, 0, 0.25);
  border: 1px solid rgba(255, 255, 255, 0.05);
  border-radius: 12px;
  padding: 12px;
  display: flex;
  flex-direction: column;
  gap: 6px;
  transition: all 0.15s;
}

.featured-item:hover {
  border-color: rgba(239, 68, 68, 0.35);
  background: rgba(255, 255, 255, 0.02);
}

.featured-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-size: 11.5px;
}

.featured-disc {
  font-weight: 700;
  color: #f87171;
  margin-left: 6px;
  margin-right: auto;
}

.featured-date {
  color: #64748b;
}

.featured-title {
  font-size: 13.5px;
  font-weight: 700;
  color: #fff;
  cursor: pointer;
}

.featured-title:hover {
  color: #f87171;
}

.featured-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-top: 4px;
}

.format-mini {
  font-size: 11px;
  color: #64748b;
}

.btn-mini-register {
  font-size: 11.5px;
  font-weight: 700;
  color: #f87171;
  text-decoration: none;
}

.btn-mini-register:hover {
  text-decoration: underline;
}

/* Disciplines directory */
.disc-directory {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.disc-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 8px 10px;
  border-radius: 8px;
  cursor: pointer;
  transition: background 0.15s;
}

.disc-row:hover {
  background: rgba(255, 255, 255, 0.05);
}

.disc-left {
  display: flex;
  align-items: center;
  gap: 10px;
}

.disc-name {
  font-size: 13px;
  font-weight: 600;
  color: #cbd5e1;
}

.disc-count {
  font-size: 12px;
  font-weight: 700;
  color: #64748b;
  background: rgba(255, 255, 255, 0.05);
  padding: 2px 8px;
  border-radius: 6px;
}

/* Telegram Widget */
.widget-tg {
  border-color: rgba(56, 189, 248, 0.25);
  background: linear-gradient(180deg, rgba(56, 189, 248, 0.06) 0%, rgba(16, 20, 31, 0.7) 100%);
}

.tg-widget-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  gap: 10px;
}

.tg-icon-circle {
  width: 44px;
  height: 44px;
  border-radius: 50%;
  background: rgba(56, 189, 248, 0.15);
  border: 1px solid rgba(56, 189, 248, 0.35);
  color: #38bdf8;
  display: flex;
  align-items: center;
  justify-content: center;
}

.tg-title {
  font-size: 15px;
  font-weight: 800;
  color: #fff;
}

.tg-desc {
  font-size: 12.5px;
  line-height: 1.5;
  color: #94a3b8;
}

.btn-widget-tg {
  margin-top: 4px;
  display: inline-block;
  background: rgba(56, 189, 248, 0.15);
  border: 1px solid rgba(56, 189, 248, 0.35);
  color: #38bdf8;
  padding: 8px 16px;
  border-radius: 10px;
  font-size: 13px;
  font-weight: 700;
  text-decoration: none;
  transition: all 0.15s;
}

.btn-widget-tg:hover {
  background: rgba(56, 189, 248, 0.25);
  color: #fff;
  transform: translateY(-1px);
}

/* MODAL STYLES */
.modal-overlay {
  position: fixed;
  inset: 0;
  z-index: 200;
  background: rgba(5, 7, 12, 0.85);
  backdrop-filter: blur(14px);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20px;
}

.modal {
  background: #0f1422;
  border: 1px solid rgba(255, 255, 255, 0.12);
  border-radius: 20px;
  width: 100%;
  max-width: 620px;
  box-shadow: 0 25px 60px rgba(0, 0, 0, 0.6);
  display: flex;
  flex-direction: column;
  overflow: hidden;
  max-height: 90vh;
}

.modal-wide {
  max-width: 860px;
}

.modal-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 18px 24px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
}

.modal-game-info {
  display: flex;
  align-items: center;
  gap: 10px;
}

.modal-disc-label {
  font-size: 14px;
  font-weight: 700;
  color: #fff;
}

.modal-mode-badge {
  font-size: 12px;
  font-weight: 700;
  color: #fbbf24;
  background: rgba(245, 158, 11, 0.15);
  padding: 2px 8px;
  border-radius: 6px;
  border: 1px solid rgba(245, 158, 11, 0.3);
}

.btn-close {
  width: 32px;
  height: 32px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #94a3b8;
  font-size: 16px;
  background: rgba(255, 255, 255, 0.05);
  transition: all 0.15s;
}

.btn-close:hover {
  background: rgba(255, 255, 255, 0.1);
  color: #fff;
}

.modal-content {
  padding: 24px;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.modal-heading {
  font-size: 22px;
  font-weight: 800;
  color: #ffffff;
  letter-spacing: -0.01em;
}

.modal-sub-head {
  font-size: 13.5px;
  color: #94a3b8;
  margin-top: 4px;
}

.modal-special-header {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.modal-stage-badges {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}

.stage-chip {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 6px 14px;
  border-radius: 10px;
  font-size: 13px;
  font-weight: 700;
}

.chip-completed {
  background: rgba(245, 158, 11, 0.15);
  border: 1px solid rgba(245, 158, 11, 0.4);
  color: #fbbf24;
}

.chip-live {
  background: rgba(16, 185, 129, 0.15);
  border: 1px solid rgba(16, 185, 129, 0.4);
  color: #34d399;
}

.chip-lan {
  background: rgba(239, 68, 68, 0.15);
  border: 1px solid rgba(239, 68, 68, 0.4);
  color: #f87171;
}

.pulse-emerald {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: #10b981;
  box-shadow: 0 0 8px #10b981;
}

.modal-block {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.block-title {
  font-size: 15px;
  font-weight: 700;
  color: #fff;
}

.block-title-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.link-ext {
  font-size: 12.5px;
  color: #38bdf8;
  font-weight: 600;
}

.modal-timeline-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
  gap: 14px;
}

.modal-stage-box {
  background: rgba(0, 0, 0, 0.3);
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: 12px;
  padding: 14px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.active-box {
  border-color: rgba(16, 185, 129, 0.35);
  background: linear-gradient(180deg, rgba(16, 185, 129, 0.05) 0%, rgba(0, 0, 0, 0.3) 100%);
}

.lan-box {
  border-color: rgba(239, 68, 68, 0.35);
  background: linear-gradient(180deg, rgba(239, 68, 68, 0.05) 0%, rgba(0, 0, 0, 0.3) 100%);
}

.box-head {
  display: flex;
  align-items: center;
  gap: 10px;
}

.day-num {
  width: 28px;
  height: 28px;
  border-radius: 8px;
  background: rgba(16, 185, 129, 0.2);
  color: #34d399;
  font-weight: 800;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 13px;
  flex-shrink: 0;
}

.lan-num {
  background: rgba(239, 68, 68, 0.2);
  color: #f87171;
}

.box-head strong {
  display: block;
  font-size: 13.5px;
  color: #fff;
}

.box-sub {
  display: block;
  font-size: 11.5px;
  color: #94a3b8;
}

.box-points {
  list-style: none;
  display: flex;
  flex-direction: column;
  gap: 4px;
  font-size: 12px;
  color: #cbd5e1;
}

.box-points strong {
  color: #fbbf24;
}

.modal-iframe-wrap {
  width: 100%;
  border-radius: 12px;
  overflow: hidden;
  border: 1px solid rgba(255, 255, 255, 0.08);
}

.modal-challonge-frame {
  width: 100%;
  height: 480px;
  border: none;
  display: block;
}

.bracket-notice-banner {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  background: rgba(0, 0, 0, 0.35);
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: 10px;
  padding: 12px 14px;
  font-size: 13px;
  color: #cbd5e1;
}

.notice-icon-box {
  color: #38bdf8;
  flex-shrink: 0;
  margin-top: 1px;
}

.modal-rules-box {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.rule-quote {
  font-size: 12.5px;
  line-height: 1.55;
  color: #cbd5e1;
  background: rgba(0, 0, 0, 0.25);
  border-left: 3px solid #ef4444;
  padding: 10px 14px;
  border-radius: 0 8px 8px 0;
}

.sub-quote {
  border-left-color: #38bdf8;
}

/* Standard Modal Details */
.meta-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 14px;
  background: rgba(0, 0, 0, 0.25);
  border: 1px solid rgba(255, 255, 255, 0.06);
  padding: 16px;
  border-radius: 12px;
}

.meta-cell {
  display: flex;
  flex-direction: column;
  gap: 3px;
}

.meta-k {
  font-size: 11px;
  text-transform: uppercase;
  color: #64748b;
  font-weight: 700;
}

.meta-v {
  font-size: 14px;
  font-weight: 600;
  color: #fff;
}

.meta-s {
  font-size: 12px;
}

.rule-link-row {
  margin-top: 4px;
}

.link-rulebook {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
  font-weight: 600;
  color: #38bdf8;
  background: rgba(56, 189, 248, 0.08);
  border: 1px solid rgba(56, 189, 248, 0.25);
  padding: 8px 14px;
  border-radius: 8px;
  text-decoration: none;
}

.registration-guide {
  display: flex;
  flex-direction: column;
  gap: 12px;
  margin-top: 6px;
}

.guide-title {
  font-size: 14px;
  font-weight: 700;
  color: #fff;
}

.guide-steps {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 10px;
}

.step-item {
  background: rgba(0, 0, 0, 0.25);
  border: 1px solid rgba(255, 255, 255, 0.06);
  border-radius: 10px;
  padding: 12px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.step-num {
  width: 24px;
  height: 24px;
  border-radius: 50%;
  background: rgba(239, 68, 68, 0.15);
  color: #f87171;
  font-weight: 800;
  font-size: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.step-desc strong {
  display: block;
  font-size: 12.5px;
  color: #fff;
  margin-bottom: 2px;
}

.step-desc span {
  font-size: 11.5px;
  color: #94a3b8;
  line-height: 1.4;
  display: block;
}

.modal-actions {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 12px;
  padding: 18px 24px;
  border-top: 1px solid rgba(255, 255, 255, 0.08);
  background: rgba(10, 13, 20, 0.5);
}

.btn-modal-hub {
  font-size: 13px;
  font-weight: 700;
  color: #0f172a;
  background: #fbbf24;
  padding: 8px 16px;
  border-radius: 8px;
  text-decoration: none;
}

.btn-modal-register {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
  color: #ffffff;
  font-size: 13px;
  font-weight: 700;
  padding: 9px 18px;
  border-radius: 8px;
  text-decoration: none;
  box-shadow: 0 4px 14px rgba(239, 68, 68, 0.35);
}

.btn-modal-register.disabled {
  background: rgba(255, 255, 255, 0.05);
  color: #64748b;
  border: 1px solid rgba(255, 255, 255, 0.08);
  box-shadow: none;
}

/* Modal Transitions */
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.2s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

/* Responsive */
@media (max-width: 1024px) {
  .layout-grid {
    grid-template-columns: 1fr;
  }
  .hero-title {
    font-size: 40px;
  }
  .stats-strip {
    flex-wrap: wrap;
    gap: 16px;
    padding: 18px 20px;
  }
  .stat-divider {
    display: none;
  }
  .stat-card {
    flex: 1 1 40%;
  }
}

@media (max-width: 768px) {
  .tournaments-hero {
    padding: 50px 16px 40px;
  }
  .hero-title {
    font-size: 32px;
  }
  .hero-description {
    font-size: 15px;
  }
  .page-container {
    padding: 24px 16px 60px;
  }
  .filter-panel {
    padding: 18px;
  }
  .filter-title-box {
    flex-direction: column;
    align-items: flex-start;
  }
  .filter-select-wrap {
    width: 100%;
  }
  .search-bar-row {
    flex-direction: column;
    align-items: stretch;
  }
  .bar-right {
    justify-content: space-between;
  }
  .guide-steps {
    grid-template-columns: 1fr;
  }
  .meta-grid {
    grid-template-columns: 1fr;
  }
}
</style>
