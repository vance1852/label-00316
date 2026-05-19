<template>
  <div class="home">
    <!-- Hero Section -->
    <section class="hero">
      <h1 class="hero-title">
        轻松上传，<span class="text-gradient">安全存储</span>
      </h1>
      <p class="hero-subtitle">
        无需登录，拖拽即传。支持任意文件类型，最大 100MB
      </p>
    </section>
    
    <!-- Main Content -->
    <main class="main">
      <div class="content-wrapper">
        <FileUpload />
        <FileHistory />
      </div>
    </main>
  </div>
</template>

<script setup>
import FileUpload from '@/components/FileUpload.vue'
import FileHistory from '@/components/FileHistory.vue'
</script>

<style lang="scss" scoped>
.home {
  position: relative;
  z-index: 10;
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
  font-size: 28px;
  font-weight: 800;
  color: var(--text-primary);
  margin-bottom: var(--space-3);
  letter-spacing: -0.03em;
  
  @media (min-width: 768px) {
    font-size: 40px;
    margin-bottom: var(--space-4);
  }
  
  @media (min-width: 1024px) {
    font-size: 48px;
  }
}

.hero-subtitle {
  font-size: 15px;
  color: var(--text-secondary);
  max-width: 500px;
  margin: 0 auto;
  
  @media (min-width: 768px) {
    font-size: 18px;
  }
}

.main {
  position: relative;
  z-index: 10;
  flex: 1;
  padding: 0 var(--space-4) var(--space-8);
  
  @media (min-width: 768px) {
    padding: 0 var(--space-6) var(--space-12);
  }
}

.content-wrapper {
  max-width: 900px;
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  gap: var(--space-6);
  
  @media (min-width: 768px) {
    gap: var(--space-8);
  }
}
</style>
