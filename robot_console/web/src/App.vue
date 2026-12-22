<!-- 公共框架：左侧导航栏（品牌、流程页面菜单、插件页面、底部工具组 系统监控/插件、设置入口、外观与语言切换），
     打开设置页时侧栏换成设置的分组菜单（返回 + 各分组），
     右侧页头 + 页面内容 + 底部状态栏。视觉风格是白色磨砂玻璃 + 科幻 HUD，颜色等变量在 style.css -->
<script setup lang="ts">
import { computed, onMounted, onUnmounted, reactive, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { ArrowRight, Back, Coin, Connection, DataLine, Grid, InfoFilled, Moon, Operation, Setting, Sunny, Umbrella, View } from '@element-plus/icons-vue'
import zhCn from 'element-plus/es/locale/lang/zh-cn'
import enLocale from 'element-plus/es/locale/lang/en'
import { footPages, homePages, mainPages, mowerPages, quadrupedPages, robotPages, warehousePages } from './router'
import { LANGS, pick, setLang } from './i18n'
import { pagePath, registry } from './plugins/host'
import { customThemes, theme, themeChoices, type Theme } from './theme'
import { pickThemeManually, prefs, rememberPage } from './settings/prefs'
import { checkUpdate, update } from './settings/update'
import { startTaskNotifier } from './settings/taskNotify'
import { useStatusStore } from './stores/status'
import { isReadOnlyPreview } from './http'
import StatusBar from './components/StatusBar.vue'
import RadarMark from './components/RadarMark.vue'
import TaskCenter from './components/TaskCenter.vue'
import PluginSlot from './components/PluginSlot.vue'

const { t, locale } = useI18n()
const route = useRoute()
const store = useStatusStore()
const preview = isReadOnlyPreview()
const replayUrl = preview ? new URL('../', document.baseURI).href : ''

// Element Plus 自带文字（表格"暂无数据"等）跟随界面语言
const epLocale = computed(() => (locale.value === 'en' ? enLocale : zhCn))
// 语言切换滑块停在第几个按钮上
const langIndex = computed(() => Math.max(0, LANGS.findIndex((l) => l.value === locale.value)))

// Appearance switch: the new look spreads from the button that was pressed
const THEME_ICON = { light: Sunny, dark: Moon } as const
function themeLabel(c: (typeof themeChoices.value)[number]) {
  return pick(c.label)
}
const activeThemeIndex = computed(() => Math.max(0, themeChoices.value.findIndex((c) => c.id === theme.value)))
function pickTheme(next: Theme, e: MouseEvent) {
  const box = (e.currentTarget as HTMLElement).getBoundingClientRect()
  pickThemeManually(next, { x: box.left + box.width / 2, y: box.top + box.height / 2 })
}

// Settings: while a settings page is open the side menu lists the settings sections; "Back" returns to the page
// that was open before (the last console page)
const SETTINGS_SECTIONS = [
  { id: 'general', icon: Operation }, { id: 'storage', icon: Coin }, { id: 'experiment', icon: DataLine },
  { id: 'safety', icon: Umbrella }, { id: 'network', icon: Connection }, { id: 'about', icon: InfoFilled },
] as const
const settingsMode = computed(() => route.path.startsWith('/settings'))
const backTo = ref('/monitor')
watch(() => route.fullPath, (path) => {
  if (route.path.startsWith('/settings') || route.path === '/') return
  backTo.value = path
  rememberPage(route.path)
}, { immediate: true })
const updateDot = computed(() => !!update.value?.newer)

const no = (i: number) => String(i + 1).padStart(2, '0')
// Number of numbered workflow pages before the plugin pages: simulation flow, real-robot pages, mower pages.
// The read-only preview shows neither robot nor mower pages (they need a real backend).
const robotCount = computed(() => (preview ? 0 : robotPages.length))
const mowerCount = computed(() => (preview ? 0 : mowerPages.length))
const warehouseCount = computed(() => (preview ? 0 : warehousePages.length))
const quadrupedCount = computed(() => (preview ? 0 : quadrupedPages.length))
const pluginBase = computed(() => mainPages.length + mowerCount.value + warehouseCount.value + quadrupedCount.value + robotCount.value)
// Pages added by plugins: their own group under the workflow pages, numbered on from them
const pluginPages = computed(() => registry.pages.map((p) => ({
  path: pagePath(p), title: pick(p.title), icon: p.icon ?? Grid,
})))
// Badges of the bottom tool entries: backend link on Monitor, plugin load problems on Plugins
const pluginIssues = computed(() => Object.keys(registry.issues).length)

// 左侧导航分组折叠状态：除「仿真控制」始终展开外，割草仿真、实车控制、插件页面及后续扩展模块默认折叠，点击切换展开/折叠
const expandedGroups = reactive<Record<string, boolean>>({})
function isGroupOpen(key: string) {
  return !!expandedGroups[key]
}
function toggleGroup(key: string) {
  expandedGroups[key] = !expandedGroups[key]
}
watch(() => route.path, (path) => {
  if (mowerPages.some((p) => p.path === path)) expandedGroups.mower = true
  else if (warehousePages.some((p) => p.path === path)) expandedGroups.warehouse = true
  else if (quadrupedPages.some((p) => p.path === path)) expandedGroups.quadruped = true
  else if (robotPages.some((p) => p.path === path)) expandedGroups.robot = true
  else if (pluginPages.value.some((p) => p.path === path)) expandedGroups.plugins = true
}, { immediate: true })
// 页头：当前页面在菜单里的序号和标题（底部工具页没有序号，显示图标）
const current = computed(() => {
  const h = homePages.find((p) => p.path === route.path)
  if (h) return { icon: h.meta.icon, title: t(h.meta.titleKey) }
  const i = mainPages.findIndex((p) => p.path === route.path)
  if (i >= 0) return { no: no(i), title: t(mainPages[i].meta.titleKey) }
  const mi = mowerPages.findIndex((p) => p.path === route.path)
  if (mi >= 0) return { no: no(mainPages.length + mi), title: t(mowerPages[mi].meta.titleKey) }
  const wi = warehousePages.findIndex((p) => p.path === route.path)
  if (wi >= 0) return { no: no(mainPages.length + mowerCount.value + wi), title: t(warehousePages[wi].meta.titleKey) }
  const qi = quadrupedPages.findIndex((p) => p.path === route.path)
  if (qi >= 0) return { no: no(mainPages.length + mowerCount.value + warehouseCount.value + qi), title: t(quadrupedPages[qi].meta.titleKey) }
  const ri = robotPages.findIndex((p) => p.path === route.path)
  if (ri >= 0) return { no: no(mainPages.length + mowerCount.value + warehouseCount.value + quadrupedCount.value + ri), title: t(robotPages[ri].meta.titleKey) }
  const j = pluginPages.value.findIndex((p) => p.path === route.path)
  if (j >= 0) return { no: no(pluginBase.value + j), title: pluginPages.value[j].title }
  const f = footPages.find((p) => p.path === route.path)
  if (f) return { icon: f.meta.icon, title: t(f.meta.titleKey) }
  const sec = SETTINGS_SECTIONS.find((x) => route.path === `/settings/${x.id}`)
  return sec ? { icon: sec.icon, title: t(`settingsNav.${sec.id}`) } : null
})

// 页头右侧的本地时钟（24 小时制，和语言无关）
const now = ref(new Date())
let clockTimer: number | undefined
const clock = computed(() => now.value.toLocaleTimeString('en-GB', { hour12: false }))

onMounted(() => {
  store.connect()
  clockTimer = window.setInterval(() => (now.value = new Date()), 1000)
  if (!preview) {
    void checkUpdate(false)
    startTaskNotifier()
  }
})
onUnmounted(() => window.clearInterval(clockTimer))
</script>

<template>
  <el-config-provider :locale="epLocale" :size="prefs.density === 'compact' ? 'small' : 'default'">
    <div class="shell">
      <aside class="rail glass">
        <div class="brand">
          <RadarMark :size="40" />
          <div class="brand-text">
            <div class="brand-1">{{ t('app.logoLine1') }}</div>
            <div class="brand-2">{{ t('app.logoLine2') }}</div>
          </div>
        </div>

        <nav v-if="settingsMode" class="nav">
          <router-link :to="backTo" class="nav-item back">
            <el-icon class="nav-icon" :size="16"><Back /></el-icon>
            <span class="nav-label">{{ t('settingsNav.back') }}</span>
          </router-link>
          <div class="nav-group">
            <span class="nav-group-label">{{ t('settingsNav.group') }}</span>
          </div>
          <router-link
            v-for="sec in SETTINGS_SECTIONS" :key="sec.id" :to="`/settings/${sec.id}`" class="nav-item"
            active-class="active" :title="t(`settingsNav.${sec.id}`)"
          >
            <el-icon class="nav-icon" :size="17"><component :is="sec.icon" /></el-icon>
            <span class="nav-label">{{ t(`settingsNav.${sec.id}`) }}</span>
            <span v-if="sec.id === 'about' && updateDot" class="tool-dot warn" :title="t('settingsNav.updateDot')" />
          </router-link>
        </nav>

        <nav v-else class="nav">
          <template v-if="!preview && homePages.length">
            <router-link
              v-for="p in homePages" :key="p.path" :to="p.path" class="nav-item home-item"
              active-class="active" :title="t(p.meta.titleKey)"
            >
              <el-icon class="nav-icon" :size="17"><component :is="p.meta.icon" /></el-icon>
              <span class="nav-label">{{ t(p.meta.titleKey) }}</span>
            </router-link>
          </template>
          <div v-if="mainPages.length" class="nav-group">
            <span class="nav-group-label">{{ t('app.simGroup') }}</span>
          </div>
          <router-link
            v-for="(p, i) in mainPages" :key="p.path" :to="p.path" class="nav-item"
            active-class="active" :class="{ planned: p.meta.step }" :title="t(p.meta.titleKey)"
          >
            <span v-if="prefs.showNumbers" class="nav-no mono">{{ no(i) }}</span>
            <el-icon class="nav-icon" :size="17"><component :is="p.meta.icon" /></el-icon>
            <span class="nav-label">{{ t(p.meta.titleKey) }}</span>
            <span v-if="p.meta.step" class="nav-soon">{{ t('planned.badge') }}</span>
          </router-link>
          <template v-if="!preview && mowerPages.length">
            <button
              type="button" class="nav-group collapsible" :class="{ open: isGroupOpen('mower') }"
              :aria-expanded="isGroupOpen('mower')" :title="t('app.mowerGroup')"
              @click="toggleGroup('mower')"
            >
              <el-icon class="nav-group-caret" :size="12"><ArrowRight /></el-icon>
              <span class="nav-group-label">{{ t('app.mowerGroup') }}</span>
            </button>
            <template v-if="isGroupOpen('mower')">
              <router-link
                v-for="(p, i) in mowerPages" :key="p.path" :to="p.path" class="nav-item" active-class="active"
                :title="t(p.meta.titleKey)"
              >
                <span v-if="prefs.showNumbers" class="nav-no mono">{{ no(mainPages.length + i) }}</span>
                <el-icon class="nav-icon" :size="17"><component :is="p.meta.icon" /></el-icon>
                <span class="nav-label">{{ t(p.meta.titleKey) }}</span>
              </router-link>
            </template>
          </template>
          <template v-if="!preview && warehousePages.length">
            <button
              type="button" class="nav-group collapsible" :class="{ open: isGroupOpen('warehouse') }"
              :aria-expanded="isGroupOpen('warehouse')" :title="t('app.warehouseGroup')"
              @click="toggleGroup('warehouse')"
            >
              <el-icon class="nav-group-caret" :size="12"><ArrowRight /></el-icon>
              <span class="nav-group-label">{{ t('app.warehouseGroup') }}</span>
            </button>
            <template v-if="isGroupOpen('warehouse')">
              <router-link
                v-for="(p, i) in warehousePages" :key="p.path" :to="p.path" class="nav-item" active-class="active"
                :title="t(p.meta.titleKey)"
              >
                <span v-if="prefs.showNumbers" class="nav-no mono">{{ no(mainPages.length + mowerPages.length + i) }}</span>
                <el-icon class="nav-icon" :size="17"><component :is="p.meta.icon" /></el-icon>
                <span class="nav-label">{{ t(p.meta.titleKey) }}</span>
              </router-link>
            </template>
          </template>
          <template v-if="!preview && quadrupedPages.length">
            <button
              type="button" class="nav-group collapsible" :class="{ open: isGroupOpen('quadruped') }"
              :aria-expanded="isGroupOpen('quadruped')" :title="t('app.quadrupedGroup')"
              @click="toggleGroup('quadruped')"
            >
              <el-icon class="nav-group-caret" :size="12"><ArrowRight /></el-icon>
              <span class="nav-group-label">{{ t('app.quadrupedGroup') }}</span>
            </button>
            <template v-if="isGroupOpen('quadruped')">
              <router-link
                v-for="(p, i) in quadrupedPages" :key="p.path" :to="p.path" class="nav-item" active-class="active"
                :title="t(p.meta.titleKey)"
              >
                <span v-if="prefs.showNumbers" class="nav-no mono">{{ no(mainPages.length + mowerPages.length + warehousePages.length + i) }}</span>
                <el-icon class="nav-icon" :size="17"><component :is="p.meta.icon" /></el-icon>
                <span class="nav-label">{{ t(p.meta.titleKey) }}</span>
              </router-link>
            </template>
          </template>
          <template v-if="!preview && robotPages.length">
            <button
              type="button" class="nav-group collapsible" :class="{ open: isGroupOpen('robot') }"
              :aria-expanded="isGroupOpen('robot')" :title="t('app.robotGroup')"
              @click="toggleGroup('robot')"
            >
              <el-icon class="nav-group-caret" :size="12"><ArrowRight /></el-icon>
              <span class="nav-group-label">{{ t('app.robotGroup') }}</span>
            </button>
            <template v-if="isGroupOpen('robot')">
              <router-link
                v-for="(p, i) in robotPages" :key="p.path" :to="p.path" class="nav-item" active-class="active"
                :title="t(p.meta.titleKey)"
              >
                <span v-if="prefs.showNumbers" class="nav-no mono">{{ no(mainPages.length + mowerPages.length + warehousePages.length + quadrupedPages.length + i) }}</span>
                <el-icon class="nav-icon" :size="17"><component :is="p.meta.icon" /></el-icon>
                <span class="nav-label">{{ t(p.meta.titleKey) }}</span>
              </router-link>
            </template>
          </template>
          <template v-if="pluginPages.length && prefs.showPluginGroup">
            <button
              type="button" class="nav-group collapsible" :class="{ open: isGroupOpen('plugins') }"
              :aria-expanded="isGroupOpen('plugins')" :title="t('app.extensions')"
              @click="toggleGroup('plugins')"
            >
              <el-icon class="nav-group-caret" :size="12"><ArrowRight /></el-icon>
              <span class="nav-group-label">{{ t('app.extensions') }}</span>
            </button>
            <template v-if="isGroupOpen('plugins')">
              <router-link
                v-for="(p, i) in pluginPages" :key="p.path" :to="p.path" class="nav-item" active-class="active"
                :title="p.title"
              >
                <span v-if="prefs.showNumbers" class="nav-no mono">{{ no(pluginBase + i) }}</span>
                <el-icon class="nav-icon" :size="17"><component :is="p.icon" /></el-icon>
                <span class="nav-label">{{ p.title }}</span>
              </router-link>
            </template>
          </template>
        </nav>

        <!-- Tool pages: a compact group at the bottom, apart from the numbered workflow above -->
        <nav v-if="!settingsMode" class="tools">
          <router-link
            v-for="p in footPages" :key="p.path" :to="p.path" class="nav-item tool"
            active-class="active" :title="t(p.meta.titleKey)"
          >
            <el-icon class="nav-icon" :size="16"><component :is="p.meta.icon" /></el-icon>
            <span class="nav-label">{{ t(p.meta.titleKey) }}</span>
            <span
              v-if="p.name === 'monitor'" class="tool-dot" :class="store.connected ? 'ok' : 'down'"
              :title="preview ? t('app.preview') : t(store.connected ? 'app.linkUp' : 'app.linkDown')"
            />
            <span
              v-else-if="p.name === 'plugins' && pluginIssues" class="tool-badge mono"
              :title="t('app.pluginIssues', { n: pluginIssues })"
            >{{ pluginIssues }}</span>
          </router-link>
        </nav>

        <div class="rail-foot">
          <router-link
            to="/settings/general" class="settings-btn" :class="{ on: settingsMode }" :title="t('settingsNav.title')"
          >
            <el-icon :size="16"><Setting /></el-icon>
            <span class="nav-label">{{ t('settingsNav.title') }}</span>
            <span v-if="updateDot" class="tool-dot warn" :title="t('settingsNav.updateDot')" />
          </router-link>
          <div class="prefs" :class="{ multi: customThemes.length > 0 }">
            <div
              class="seg seg-theme" role="group" :aria-label="t('app.theme')"
              :style="{ '--i': activeThemeIndex, '--n': themeChoices.length }"
            >
              <span class="thumb" />
              <button
                v-for="th in themeChoices" :key="th.id" :class="{ on: theme === th.id }" :aria-pressed="theme === th.id"
                :title="themeLabel(th)" :aria-label="themeLabel(th)" :data-theme="th.id"
                @click="pickTheme(th.id, $event)"
              >
                <el-icon :size="14"><component :is="th.builtin ? THEME_ICON[th.id as 'light' | 'dark'] : View" /></el-icon>
              </button>
            </div>
            <div class="seg" role="group" :aria-label="t('app.language')" :style="{ '--i': langIndex }">
              <span class="thumb" />
              <button
                v-for="l in LANGS" :key="l.value" :class="{ on: locale === l.value }"
                :aria-pressed="locale === l.value" @click="setLang(l.value)"
              >{{ l.label }}</button>
            </div>
          </div>
          <div class="stamp mono">ROS 2 · Humble</div>
        </div>
      </aside>

      <div class="stage">
        <header class="topbar">
          <div v-if="current" class="crumb">
            <span v-if="current.no && prefs.showNumbers" class="crumb-no mono">{{ current.no }}</span>
            <el-icon v-else-if="current.icon" class="crumb-icon" :size="18"><component :is="current.icon" /></el-icon>
            <h1>{{ current.title }}</h1>
            <span class="crumb-path mono">{{ route.path }}</span>
          </div>
          <PluginSlot v-for="h in registry.header" :key="h.key" :plugin-id="h.pluginId" :component="h.component" />
          <TaskCenter />
          <div v-if="prefs.showClock" class="clock">
            <span class="clock-label">{{ t('app.localTime') }}</span>
            <span class="clock-time mono">{{ clock }}</span>
          </div>
        </header>

        <div v-if="preview" class="preview-note glass">
          <strong>{{ t('app.preview') }}</strong>
          <span>{{ t('app.previewHint') }}</span>
          <a :href="replayUrl">{{ t('app.previewReplay') }} ↗</a>
        </div>

        <main class="content">
          <router-view v-slot="{ Component }">
            <transition name="page" mode="out-in">
              <component :is="Component" :key="route.path" />
            </transition>
          </router-view>
        </main>

        <StatusBar />
      </div>
    </div>
  </el-config-provider>
</template>

<style scoped>
.preview-note {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 4px 12px;
  padding: 8px 12px;
  border-radius: 12px;
  font-size: 12px;
  color: var(--ink-2);
}
.preview-note strong, .preview-note a { color: var(--ink); }
.preview-note a { margin-left: auto; text-underline-offset: 3px; }
.shell {
  display: grid;
  grid-template-columns: 220px minmax(0, 1fr);
  gap: 14px;
  height: 100%;
  padding: 14px;
  box-sizing: border-box;
}

/* ---------------- 左侧导航栏 ---------------- */
.rail {
  display: flex;
  flex-direction: column;
  min-height: 0;
  padding: 18px 12px 14px;
  border-radius: 20px;
}
.brand {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 0 6px 18px;
  margin-bottom: 10px;
  border-bottom: 1px solid var(--hairline);
}
.brand-1 {
  font-size: 18px;
  font-weight: 700;
  letter-spacing: 0.12em;
  background: var(--accent-grad);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
}
.brand-2 {
  margin-top: 2px;
  font-size: 12px;
  color: var(--ink-2);
  letter-spacing: 0.04em;
}
.nav {
  display: flex;
  flex-direction: column;
  gap: 4px;
  flex: 1;
  /* Plugin pages can make the menu longer than a short window: scroll it. The negative margin + padding keep
     the active marker (left of the item) inside the scroll box */
  min-height: 0;
  overflow-y: auto;
  scrollbar-width: thin;
  margin: 0 -12px;
  padding: 0 12px;
}
.nav-group {
  flex: none;
  display: flex;
  align-items: center;
  gap: 8px;
  margin: 10px 10px 2px;
  font-size: 11px;
  color: var(--ink-3);
}
/* hairline after the label, running to the right edge of the menu */
.nav-group::after {
  content: '';
  flex: 1;
  height: 1px;
  background: var(--hairline);
}
button.nav-group.collapsible {
  width: calc(100% - 12px);
  margin: 10px 6px 2px;
  padding: 5px 6px;
  border: none;
  border-radius: 8px;
  background: transparent;
  font: inherit;
  font-size: 11px;
  color: var(--ink-3);
  cursor: pointer;
  text-align: left;
  transition: background 0.18s, color 0.18s;
}
button.nav-group.collapsible:hover {
  background: rgba(var(--paper-rgb), 0.55);
  color: var(--ink);
}
button.nav-group.collapsible:focus-visible {
  outline: 2px solid var(--accent);
  outline-offset: -2px;
}
.nav-group-caret {
  flex: none;
  transition: transform 0.2s ease, color 0.2s ease;
  opacity: 0.8;
}
button.nav-group.collapsible.open .nav-group-caret {
  transform: rotate(90deg);
  color: var(--accent);
  opacity: 1;
}
.nav-item {
  flex: none;
  position: relative;
  display: flex;
  align-items: center;
  gap: 10px;
  height: 42px;
  padding: 0 10px;
  border-radius: 12px;
  color: var(--ink-2);
  font-size: 14px;
  text-decoration: none;
  transition: background 0.2s, color 0.2s;
}
.nav-item:hover {
  background: rgba(var(--paper-rgb), 0.6);
  color: var(--ink);
}
.nav-item:focus-visible {
  outline: 2px solid var(--accent);
  outline-offset: -2px;
}
.nav-no {
  font-size: 10.5px;
  color: var(--ink-3);
  opacity: 0.8;
}
.nav-label {
  flex: 1;
  min-width: 0;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.nav-soon {
  padding: 2px 6px;
  border-radius: 6px;
  font-size: 10.5px;
  color: var(--ink-3);
  background: var(--hairline);
}
.nav-item.planned .nav-icon,
.nav-item.planned .nav-label {
  opacity: 0.75;
}
/* 当前页面：亮白底 + 左侧发光竖条 */
.nav-item.active {
  background: var(--glass-strong);
  color: var(--ink);
  font-weight: 600;
  box-shadow: 0 0 0 1px rgba(var(--accent-rgb), 0.12), 0 6px 16px -10px rgba(var(--accent-rgb), 0.6);
}
.nav-item.active::before {
  content: '';
  position: absolute;
  left: -12px;
  top: 10px;
  bottom: 10px;
  width: 3px;
  border-radius: 0 3px 3px 0;
  background: var(--accent-grad);
  box-shadow: 0 0 10px rgba(var(--accent-rgb), 0.75);
}
.nav-item.active .nav-no,
.nav-item.active .nav-icon {
  color: var(--accent);
  opacity: 1;
}

/* 底部工具组：系统监控、插件。比上面的流程菜单矮一些、没有序号 */
.tools {
  display: flex;
  flex-direction: column;
  gap: 2px;
  padding-top: 10px;
  margin: 8px -12px 0;
  padding-inline: 12px;
  border-top: 1px solid var(--hairline);
}
.nav-item.tool {
  height: 36px;
  font-size: 13.5px;
}
.nav-item.tool.active::before {
  top: 8px;
  bottom: 8px;
}
/* backend link: green when the status socket is up, red while it reconnects */
.tool-dot {
  flex: none;
  width: 7px;
  height: 7px;
  margin-right: 3px;
  border-radius: 50%;
}
.tool-dot.ok {
  background: var(--ok);
  box-shadow: 0 0 0 3px color-mix(in srgb, var(--ok) 18%, transparent);
}
.tool-dot.warn {
  background: var(--warn);
  box-shadow: 0 0 0 3px color-mix(in srgb, var(--warn) 18%, transparent);
}
.tool-dot.down {
  background: var(--bad);
  box-shadow: 0 0 0 3px color-mix(in srgb, var(--bad) 18%, transparent);
}
.tool-badge {
  flex: none;
  min-width: 18px;
  height: 18px;
  padding: 0 5px;
  border-radius: 9px;
  box-sizing: border-box;
  font-size: 11px;
  line-height: 18px;
  text-align: center;
  color: var(--warn);
  background: color-mix(in srgb, var(--warn) 14%, transparent);
}

/* Settings entry at the bottom of the side menu (above the theme / language switches) */
.settings-btn {
  display: flex;
  align-items: center;
  gap: 10px;
  height: 36px;
  padding: 0 10px;
  border-radius: 11px;
  font-size: 13.5px;
  color: var(--ink-2);
  text-decoration: none;
  background: rgba(var(--tint-rgb), 0.06);
  transition: background 0.2s, color 0.2s;
}
.settings-btn:hover { color: var(--ink); background: rgba(var(--paper-rgb), 0.7); }
.settings-btn.on { color: var(--accent); background: var(--glass-strong); font-weight: 600; }
.settings-btn:focus-visible { outline: 2px solid var(--accent); outline-offset: -2px; }
.nav-item.back { height: 36px; font-size: 13.5px; }
html.density-compact .nav-item { height: 36px; }
html.density-compact .nav-item.tool,
html.density-compact .nav-item.back { height: 32px; }
.rail-foot {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-top: 10px;
  padding-top: 12px;
  border-top: 1px solid var(--hairline);
}
/* 外观 + 语言：一行两个分段按钮，滑块滑到当前选项；自定义主题超过 2 个时换行并列 */
.prefs {
  display: grid;
  grid-template-columns: auto 1fr;
  gap: 8px;
}
.prefs.multi {
  grid-template-columns: 1fr;
}
.seg {
  position: relative;
  display: grid;
  grid-template-columns: 1fr 1fr;
  padding: 3px;
  border-radius: 11px;
  background: rgba(var(--tint-rgb), 0.06);
}
.seg-theme {
  grid-template-columns: repeat(var(--n, 2), minmax(28px, 1fr));
}
.seg-theme .thumb {
  width: calc((100% - 6px) / var(--n, 2));
}
.thumb {
  position: absolute;
  top: 3px;
  left: 3px;
  width: calc(50% - 3px);
  height: calc(100% - 6px);
  border-radius: 8px;
  background: var(--paper);
  box-shadow: 0 2px 8px -2px rgba(var(--shade-rgb), 0.25);
  transform: translateX(calc(var(--i) * 100%));
  transition: transform 0.25s cubic-bezier(0.3, 0.7, 0.4, 1);
}
.seg button {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 5px;
  height: 28px;
  padding: 0;
  border: none;
  background: none;
  font: inherit;
  font-size: 12.5px;
  color: var(--ink-3);
  cursor: pointer;
  transition: color 0.2s;
}
.seg button.on {
  color: var(--accent);
  font-weight: 600;
}
.seg button:focus-visible {
  outline: 2px solid var(--accent);
  border-radius: 8px;
}
.stamp {
  text-align: center;
  font-size: 10.5px;
  letter-spacing: 0.08em;
  color: var(--ink-3);
}

/* ---------------- 右侧 ---------------- */
.stage {
  display: flex;
  flex-direction: column;
  gap: 12px;
  min-width: 0;
  min-height: 0;
}
.topbar {
  display: flex;
  align-items: flex-end;
  gap: 16px;
  padding: 4px 6px 0;
}
.crumb {
  display: flex;
  align-items: baseline;
  gap: 12px;
}
.crumb-no {
  font-size: 13px;
  font-weight: 600;
  color: var(--accent);
}
.crumb-icon {
  align-self: center;
  color: var(--accent);
}
.crumb h1 {
  margin: 0;
  font-size: 24px;
  font-weight: 650;
  letter-spacing: 0.01em;
}
.crumb-path {
  font-size: 12px;
  color: var(--ink-3);
}
.clock {
  margin-left: auto;
  display: flex;
  flex-direction: column;
  align-items: flex-end;
}
.clock-label {
  font-size: 11px;
  color: var(--ink-3);
}
.clock-time {
  font-size: 18px;
  font-weight: 500;
  letter-spacing: 0.04em;
}
.content {
  flex: 1;
  min-height: 0;
  overflow: auto;
  /* 留一点内边距，面板的阴影和角标不会被裁掉 */
  margin: -6px;
  padding: 6px;
}

/* 切换页面：淡入 + 轻微上移 */
.page-enter-active,
.page-leave-active {
  transition: opacity 0.18s ease, transform 0.18s ease;
}
.page-enter-from {
  opacity: 0;
  transform: translateY(6px);
}
.page-leave-to {
  opacity: 0;
}

/* 窗口较窄时，导航栏收成只有图标 */
@media (max-width: 1180px) {
  .shell {
    grid-template-columns: 68px minmax(0, 1fr);
  }
  .rail {
    padding-inline: 8px;
  }
  .brand {
    justify-content: center;
    padding-inline: 0;
  }
  .brand-text,
  .nav-no,
  .nav-label,
  .nav-soon,
  .nav-group-label,
  .stamp {
    display: none;
  }
  .nav-group {
    margin-inline: 8px;
  }
  button.nav-group.collapsible {
    width: auto;
    justify-content: center;
    margin-inline: 4px;
    padding: 5px 4px;
  }
  button.nav-group.collapsible::after {
    display: none;
  }
  .nav-item {
    justify-content: center;
    padding: 0;
  }
  .nav-item.active::before {
    left: -8px;
  }
  /* icon-only rail: the status dot and the issue count sit on the icon's corner */
  .tool-dot,
  .tool-badge {
    position: absolute;
    top: 6px;
    right: 8px;
    margin: 0;
  }
  .tool-badge {
    min-width: 15px;
    height: 15px;
    padding: 0 3px;
    font-size: 10px;
    line-height: 15px;
    top: 3px;
    right: 4px;
  }
  .prefs,
  .seg,
  .seg-theme {
    grid-template-columns: 1fr;
  }
  .thumb,
  .seg-theme .thumb {
    width: calc(100% - 6px);
    height: calc(50% - 3px);
    transform: translateY(calc(var(--i) * 100%));
  }
  .seg-theme .thumb {
    height: calc((100% - 6px) / var(--n, 2));
  }
}
</style>
