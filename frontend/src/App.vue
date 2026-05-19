<template>
  <div class="app">
    <!-- Animated Background -->
    <div class="bg-decoration">
      <div class="blob blob-1"></div>
      <div class="blob blob-2"></div>
      <div class="blob blob-3"></div>
    </div>
    
    <!-- Header -->
    <header class="header" v-if="!isTaskUploadPage">
      <div class="header-content">
        <router-link to="/" class="logo">
          <div class="logo-icon">
            <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
              <path d="M12 2L2 7L12 12L22 7L12 2Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
              <path d="M2 17L12 22L22 17" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
              <path d="M2 12L12 17L22 12" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
          </div>
          <span class="logo-text">FileFlow</span>
        </router-link>
        <nav class="nav">
          <router-link to="/" class="nav-link" :class="{ active: route.path === '/' }">
            快速上传
          </router-link>
          <router-link to="/tasks" class="nav-link" :class="{ active: route.path.startsWith('/tasks') }">
            收集任务
          </router-link>
        </nav>
      </div>
    </header>
    
    <!-- Main Content -->
    <main class="app-main">
      <router-view />
    </main>
    
    <!-- Footer -->
    <footer class="footer" v-if="!isTaskUploadPage">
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
import { computed } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()

const isTaskUploadPage = computed(() => route.path.startsWith('/c/'))
</script>

<style lang="scss" scoped>
.app {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  position: relative;
  overflow-x: hidden;
}

// Animated Background - Blue Theme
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
    width: 600px;
    height: 600px;
    background: linear-gradient(135deg, rgba(37, 99, 235, 0.3), rgba(14, 165, 233, 0.2));
    top: -200px;
    right: -200px;
    animation-delay: 0s;
  }
  
  &-2 {
    width: 400px;
    height: 400px;
    background: linear-gradient(135deg, rgba(59, 130, 246, 0.2), rgba(37, 99, 235, 0.15));
    bottom: -100px;
    left: -100px;
    animation-delay: -5s;
  }
  
  &-3 {
    width: 300px;
    height: 300px;
    background: linear-gradient(135deg, rgba(14, 165, 233, 0.2), rgba(6, 182, 212, 0.1));
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%);
    animation-delay: -10s;
  }
}

// Header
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
  max-width: 1100px;
  margin: 0 auto;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.logo {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  text-decoration: none;
  
  @media (min-width: 768px) {
    gap: var(--space-3);
  }
}

.logo-icon {
  width: 36px;
  height: 36px;
  background: var(--primary-gradient);
  border-radius: var(--radius-md);
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  
  svg {
    width: 20px;
    height: 20px;
  }
  
  @media (min-width: 768px) {
    width: 40px;
    height: 40px;
    
    svg {
      width: 24px;
      height: 24px;
    }
  }
}

.logo-text {
  font-size: 20px;
  font-weight: 700;
  background: var(--primary-gradient);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  
  @media (min-width: 768px) {
    font-size: 22px;
  }
}

.nav {
  display: flex;
  gap: var(--space-4);
}

.nav-link {
  padding: var(--space-2) var(--space-4);
  font-size: 14px;
  font-weight: 500;
  color: var(--text-secondary);
  text-decoration: none;
  border-radius: var(--radius-md);
  transition: all var(--transition-fast);
  
  &:hover {
    color: var(--primary-color);
    background: rgba(37, 99, 235, 0.05);
  }
  
  &.active {
    color: var(--primary-color);
    background: rgba(37, 99, 235, 0.1);
  }
}

// Main Content
.app-main {
  flex: 1;
  display: flex;
  flex-direction: column;
  position: relative;
  z-index: 5;
}

// Footer
.footer {
  position: relative;
  z-index: 10;
  padding: var(--space-4);
  background: rgba(255, 255, 255, 0.8);
  backdrop-filter: blur(20px);
  border-top: 1px solid var(--border-light);
  
  @media (min-width: 768px) {
    padding: var(--space-6);
  }
}

.footer-content {
  max-width: 1100px;
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--space-2);
  text-align: center;
  
  p {
    font-size: 13px;
    color: var(--text-secondary);
    
    @media (min-width: 768px) {
      font-size: 14px;
    }
  }
}

.footer-links {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: var(--space-3);
  font-size: 12px;
  color: var(--text-tertiary);
  
  @media (min-width: 768px) {
    gap: var(--space-6);
    font-size: 13px;
  }
}

// Animations
@keyframes float {
  0%, 100% { transform: translate(0, 0) rotate(0deg); }
  25% { transform: translate(20px, -20px) rotate(5deg); }
  50% { transform: translate(-10px, 20px) rotate(-5deg); }
  75% { transform: translate(-20px, -10px) rotate(3deg); }
}
</style>
