<template>
  <div class="app-container">
    <header class="app-header">
      <div class="header-content">
        <el-icon class="logo-icon"><Upload /></el-icon>
        <h1 class="app-title">文件收集系统</h1>
      </div>
    </header>
    
    <main class="app-main">
      <div class="content-wrapper">
        <FileUpload />
        <FileHistory />
      </div>
    </main>
    
    <footer class="app-footer">
      <p>© 2024 文件收集系统 - 安全便捷的文件上传服务</p>
    </footer>
  </div>
</template>

<script setup>
import FileUpload from './components/FileUpload.vue'
import FileHistory from './components/FileHistory.vue'
</script>

<style lang="scss" scoped>
.app-container {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  background-color: var(--bg-color);
}

.app-header {
  background: linear-gradient(135deg, var(--primary-color) 0%, #66b1ff 100%);
  padding: 24px 0;
  box-shadow: 0 2px 12px rgba(64, 158, 255, 0.3);
}

.header-content {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 24px;
  display: flex;
  align-items: center;
  gap: 12px;
}

.logo-icon {
  font-size: 32px;
  color: #fff;
}

.app-title {
  font-size: 24px;
  font-weight: 600;
  color: #fff;
  margin: 0;
}

.app-main {
  flex: 1;
  padding: 32px 24px;
}

.content-wrapper {
  max-width: 1200px;
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.app-footer {
  background-color: #fff;
  padding: 16px 24px;
  text-align: center;
  border-top: 1px solid var(--border-color);
  
  p {
    margin: 0;
    color: var(--text-secondary);
    font-size: 12px;
  }
}
</style>
