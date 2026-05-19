<template>
  <div class="app">
    <div class="bg-decoration">
      <div class="blob blob-1"></div>
      <div class="blob blob-2"></div>
      <div class="blob blob-3"></div>
    </div>

    <header class="header" v-if="isPublicRoute">
      <div class="header-content">
        <div class="logo">
          <div class="logo-icon">
            <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
              <path d="M12 2L2 7L12 12L22 7L12 2Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
              <path d="M2 17L12 22L22 17" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
              <path d="M2 12L12 17L22 12" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
          </div>
          <span class="logo-text">FileFlow</span>
        </div>
        <div class="header-badge">
          <span class="badge-dot"></span>
          <span>安全传输</span>
        </div>
      </div>
    </header>

    <header class="header" v-else>
      <div class="header-content">
        <div class="logo" @click="goHome">
          <div class="logo-icon">
            <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
              <path d="M12 2L2 7L12 12L22 7L12 2Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
              <path d="M2 17L12 22L22 17" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
              <path d="M2 12L12 17L22 12" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
          </div>
          <span class="logo-text">FileFlow</span>
        </div>

        <nav class="nav-tabs">
          <button class="nav-tab" :class="{ active: route.name === 'home' }" @click="goHome">
            <svg viewBox="0 0 24 24" fill="none">
              <path d="M12 3V13M5 8L12 3L19 8M5 8V18C5 19.1 5.9 20 7 20H17C18.1 20 19 19.1 19 18V8" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
            <span>首页</span>
          </button>
          <button class="nav-tab" :class="{ active: route.name === 'tasks' || route.name === 'task-detail' }" @click="goTasks">
            <svg viewBox="0 0 24 24" fill="none">
              <rect x="3" y="4" width="18" height="16" rx="2" stroke="currentColor" stroke-width="2"/>
              <path d="M8 2V6M16 2V6M3 10H21" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
            </svg>
            <span>收集任务</span>
          </button>
        </nav>

        <div class="header-badge">
          <span class="badge-dot"></span>
          <span>安全传输</span>
        </div>
      </div>
    </header>

    <section class="hero" v-if="route.name === 'home'">
      <h1 class="hero-title">
        轻松上传，<span class="text-gradient">安全存储</span>
      </h1>
      <p class="hero-subtitle">
        无需登录，拖拽即传。支持任意文件类型，最大 100MB
      </p>
    </section>

    <main class="main" :class="{ 'no-pad': isPublicRoute }">
      <div class="content-wrapper">
        <router-view />
      </div>
    </main>

    <footer class="footer" v-if="!isPublicRoute">
      <div class="footer-content">
        <p>© 2024 FileFlow · 安全便捷的文件收集服务</p>
        <div class="footer-links">
          <span>🔒 端到端加密</span>
          <span>⚡ 极速传输</span>
          <span>🌍 全球可用</span>
        </div>
      </div>
    </footer>
  </div>
</template>

<script setup>
import { computed } from "vue";
import { useRoute, useRouter } from "vue-router";

const route = useRoute();
const router = useRouter();

const isPublicRoute = computed(() => route.name === "task-public");

function goHome() {
  if (route.name !== "home") router.push("/");
}

function goTasks() {
  if (route.name !== "tasks") router.push("/tasks");
}
</script>

<style lang="scss" scoped>
.app {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  position: relative;
  overflow-x: hidden;
}

.bg-decoration {
  position: fixed;
  inset: 0;
  pointer-events: none;
  overflow: hidden;
  z-index: 0;
}

.blob {
  position: absolute;
  border-radius: 50%;
  filter: blur(80px);
  opacity: 0.5;
  animation: float 20s ease-in-out infinite;

  &-1 {
    width: 600px; height: 600px;
    background: linear-gradient(135deg, rgba(37, 99, 235, 0.3), rgba(14, 165, 233, 0.2));
    top: -200px; right: -200px;
  }
  &-2 {
    width: 400px; height: 400px;
    background: linear-gradient(135deg, rgba(59, 130, 246, 0.2), rgba(37, 99, 235, 0.15));
    bottom: -100px; left: -100px;
    animation-delay: -5s;
  }
  &-3 {
    width: 300px; height: 300px;
    background: linear-gradient(135deg, rgba(14, 165, 233, 0.2), rgba(6, 182, 212, 0.1));
    top: 50%; left: 50%;
    transform: translate(-50%, -50%);
    animation-delay: -10s;
  }
}

.header {
  position: relative;
  z-index: 10;
  padding: var(--space-3) var(--space-4);
  background: rgba(255, 255, 255, 0.8);
  backdrop-filter: blur(20px);
  border-bottom: 1px solid var(--border-light);

  @media (min-width: 768px) {
    padding: var(--space-4) var(--space-6);
  }
}

.header-content {
  max-width: 900px;
  margin: 0 auto;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-4);
}

.logo {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  cursor: pointer;

  @media (min-width: 768px) { gap: var(--space-3); }
}

.logo-icon {
  width: 36px; height: 36px;
  background: var(--primary-gradient);
  border-radius: var(--radius-md);
  display: flex; align-items: center; justify-content: center; color: white;

  svg { width: 20px; height: 20px; }

  @media (min-width: 768px) {
    width: 40px; height: 40px;
    svg { width: 24px; height: 24px; }
  }
}

.logo-text {
  font-size: 20px; font-weight: 700;
  background: var(--primary-gradient);
  -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text;

  @media (min-width: 768px) { font-size: 22px; }
}

.nav-tabs {
  display: flex;
  gap: var(--space-1);
  background: var(--bg-secondary);
  padding: 4px;
  border-radius: var(--radius-md);
}

.nav-tab {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px 14px;
  background: transparent;
  border: none;
  border-radius: var(--radius-sm);
  font-size: 13px;
  font-weight: 500;
  color: var(--text-secondary);
  cursor: pointer;
  transition: all var(--transition-fast);

  svg { width: 16px; height: 16px; }

  &:hover { color: var(--primary-color); }

  &.active {
    background: var(--bg-card);
    color: var(--primary-color);
    box-shadow: var(--shadow-sm);
  }
}

.header-badge {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  padding: var(--space-1) var(--space-3);
  background: rgba(16, 185, 129, 0.1);
  border-radius: var(--radius-full);
  font-size: 12px; font-weight: 500; color: var(--success-color);

  @media (min-width: 768px) {
    padding: var(--space-2) var(--space-4);
    font-size: 13px;
  }
}

.badge-dot {
  width: 6px; height: 6px;
  background: var(--success-color);
  border-radius: 50%;
  animation: pulse-ring 2s ease-out infinite;

  @media (min-width: 768px) { width: 8px; height: 8px; }
}

.hero {
  position: relative;
  z-index: 10;
  text-align: center;
  padding: var(--space-8) var(--space-4) var(--space-6);

  @media (min-width: 768px) {
    padding: var(--space-12) var(--space-6) var(--space-8);
  }
}

.hero-title {
  font-size: 28px; font-weight: 800; color: var(--text-primary);
  margin-bottom: var(--space-3); letter-spacing: -0.03em;

  @media (min-width: 768px) { font-size: 40px; margin-bottom: var(--space-4); }
  @media (min-width: 1024px) { font-size: 48px; }
}

.hero-subtitle {
  font-size: 15px; color: var(--text-secondary); max-width: 500px; margin: 0 auto;

  @media (min-width: 768px) { font-size: 18px; }
}

.main {
  position: relative;
  z-index: 10;
  flex: 1;
  padding: 0 var(--space-4) var(--space-8);

  &.no-pad { padding: 0; }

  @media (min-width: 768px) { padding: 0 var(--space-6) var(--space-12); }
}

.content-wrapper {
  max-width: 900px;
  margin: 0 auto;
}

.footer {
  position: relative;
  z-index: 10;
  padding: var(--space-4);
  background: rgba(255, 255, 255, 0.8);
  backdrop-filter: blur(20px);
  border-top: 1px solid var(--border-light);

  @media (min-width: 768px) { padding: var(--space-6); }
}

.footer-content {
  max-width: 900px;
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--space-2);
  text-align: center;

  p { font-size: 13px; color: var(--text-secondary); @media (min-width: 768px) { font-size: 14px; } }
}

.footer-links {
  display: flex; flex-wrap: wrap; justify-content: center;
  gap: var(--space-3); font-size: 12px; color: var(--text-tertiary);
  @media (min-width: 768px) { gap: var(--space-6); font-size: 13px; }
}

@keyframes float {
  0%, 100% { transform: translate(0, 0) rotate(0deg); }
  25% { transform: translate(20px, -20px) rotate(5deg); }
  50% { transform: translate(-10px, 20px) rotate(-5deg); }
  75% { transform: translate(-20px, -10px) rotate(3deg); }
}

@keyframes pulse-ring {
  0% { box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.4); }
  70% { box-shadow: 0 0 0 8px rgba(16, 185, 129, 0); }
  100% { box-shadow: 0 0 0 0 rgba(16, 185, 129, 0); }
}
</style>
