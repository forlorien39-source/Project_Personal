<template>
  <div class="admin-layout">
    <el-container>
      <!-- 头部导航 -->
      <el-header class="layout-header">
        <div class="header-left">
          <el-icon class="logo-icon"><Setting /></el-icon>
          <span class="title">自习室管理系统</span>
          <el-tag class="admin-tag" effect="dark">管理员</el-tag>
        </div>
        <div class="header-right">
          <div class="user-info">
            <el-avatar :size="36" class="user-avatar">
              <el-icon><UserFilled /></el-icon>
            </el-avatar>
            <span class="welcome">{{ user.name || user.username }}</span>
          </div>
          <el-button type="danger" :icon="SwitchButton" @click="handleLogout">退出登录</el-button>
        </div>
      </el-header>
      
      <el-container>
        <!-- 侧边栏 -->
        <el-aside width="220px" class="layout-aside">
          <el-scrollbar class="menu-scrollbar">
            <el-menu
              :default-active="activeMenu"
              router
              class="el-menu-vertical"
              :unique-opened="true"
            >
              <el-menu-item index="/admin/dashboard" class="menu-item">
                <el-icon class="menu-icon"><DataAnalysis /></el-icon>
                <span class="menu-title">数据统计</span>
              </el-menu-item>
              
              <el-menu-item index="/admin/study-rooms" class="menu-item">
                <el-icon class="menu-icon"><School /></el-icon>
                <span class="menu-title">自习室管理</span>
              </el-menu-item>
              
              <el-menu-item index="/admin/seats" class="menu-item">
                <el-icon class="menu-icon"><Location /></el-icon>
                <span class="menu-title">座位管理</span>
              </el-menu-item>
              
              <el-menu-item index="/admin/students" class="menu-item">
                <el-icon class="menu-icon"><User /></el-icon>
                <span class="menu-title">学生管理</span>
              </el-menu-item>
              
              <el-menu-item index="/admin/bookings" class="menu-item">
                <el-icon class="menu-icon"><Tickets /></el-icon>
                <span class="menu-title">预约管理</span>
              </el-menu-item>
              
              <el-menu-item index="/admin/violations" class="menu-item">
                <el-icon class="menu-icon"><Warning /></el-icon>
                <span class="menu-title">违规管理</span>
              </el-menu-item>
              
              <el-menu-item index="/admin/cleanup-requests" class="menu-item">
                <el-icon class="menu-icon"><Delete /></el-icon>
                <span class="menu-title">清理申请</span>
                <el-badge 
                  v-if="pendingCleanupCount > 0" 
                  :value="pendingCleanupCount" 
                  class="menu-badge"
                  type="danger"
                />
              </el-menu-item>
              
              <el-menu-item index="/admin/config" class="menu-item">
                <el-icon class="menu-icon"><Tools /></el-icon>
                <span class="menu-title">系统配置</span>
              </el-menu-item>
            </el-menu>
          </el-scrollbar>
        </el-aside>
        
        <!-- 主内容区 -->
        <el-main class="layout-main">
          <div class="main-content">
            <router-view v-slot="{ Component }">
              <transition name="fade-transform" mode="out-in">
                <component :is="Component" />
              </transition>
            </router-view>
          </div>
        </el-main>
      </el-container>
    </el-container>
  </div>
</template>

<script>
import { ref, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessageBox } from 'element-plus'
import { SwitchButton, UserFilled } from '@element-plus/icons-vue'
import { getCleanupRequests } from '@/api'

export default {
  name: 'AdminLayout',
  components: {
    SwitchButton,
    UserFilled
  },
  setup() {
    const router = useRouter()
    const route = useRoute()
    
    const user = ref(JSON.parse(localStorage.getItem('user') || '{}'))
    const activeMenu = computed(() => route.path)
    const pendingCleanupCount = ref(0)
    
    // 加载待处理清理申请数量
    const loadPendingCleanupCount = async () => {
      try {
        const res = await getCleanupRequests({ status: 'pending' })
        pendingCleanupCount.value = res.data.length
      } catch (error) {
        console.error('加载清理申请数量失败:', error)
      }
    }
    
    const handleLogout = () => {
      ElMessageBox.confirm('确定要退出登录吗？', '提示', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }).then(() => {
        localStorage.removeItem('token')
        localStorage.removeItem('user')
        router.push('/login')
      })
    }
    
    onMounted(() => {
      loadPendingCleanupCount()
      // 每30秒刷新一次待处理数量
      setInterval(loadPendingCleanupCount, 30000)
    })
    
    return {
      user,
      activeMenu,
      pendingCleanupCount,
      handleLogout,
      SwitchButton
    }
  }
}
</script>

<style scoped>
.admin-layout {
  width: 100%;
  min-height: 100vh;
  background: #f0f2f5;
}

.el-container {
  min-height: 100vh;
}

/* 头部样式 */
.layout-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.15);
  padding: 0 24px;
  height: 64px;
  position: relative;
  z-index: 100;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 16px;
}

.logo-icon {
  font-size: 32px;
  animation: rotate 20s linear infinite;
}

@keyframes rotate {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

.title {
  font-size: 22px;
  font-weight: bold;
  letter-spacing: 1px;
  text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.2);
}

.admin-tag {
  font-size: 12px;
  border-radius: 12px;
  padding: 4px 12px;
  background: rgba(255, 255, 255, 0.2);
  border: 1px solid rgba(255, 255, 255, 0.4);
}

.header-right {
  display: flex;
  align-items: center;
  gap: 20px;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 8px 16px;
  background: rgba(255, 255, 255, 0.15);
  border-radius: 24px;
  backdrop-filter: blur(10px);
  transition: all 0.3s;
}

.user-info:hover {
  background: rgba(255, 255, 255, 0.25);
  transform: translateY(-2px);
}

.user-avatar {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: 2px solid white;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2);
}

.welcome {
  font-size: 14px;
  font-weight: 500;
}

/* 侧边栏样式 */
.layout-aside {
  background: #ffffff;
  box-shadow: 2px 0 8px rgba(0, 0, 0, 0.08);
  transition: all 0.3s;
}

.menu-scrollbar {
  height: calc(100vh - 64px);
}

.el-menu-vertical {
  border-right: none;
  padding: 16px 8px;
}

.menu-item {
  margin: 6px 0;
  border-radius: 8px;
  transition: all 0.3s;
  position: relative;
  overflow: visible;
}

.menu-item:hover {
  background: linear-gradient(135deg, #667eea15 0%, #764ba215 100%) !important;
  transform: translateX(4px);
}

.menu-item.is-active {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
  color: white !important;
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
}

.menu-item.is-active .menu-icon,
.menu-item.is-active .menu-title {
  color: white !important;
}

.menu-icon {
  font-size: 18px;
  margin-right: 8px;
  transition: all 0.3s;
}

.menu-title {
  font-size: 14px;
  font-weight: 500;
  transition: all 0.3s;
}

.menu-badge {
  position: absolute;
  right: 16px;
  top: 50%;
  transform: translateY(-50%);
  animation: pulse 2s infinite;
}

@keyframes pulse {
  0%, 100% { transform: translateY(-50%) scale(1); }
  50% { transform: translateY(-50%) scale(1.1); }
}

/* 主内容区 */
.layout-main {
  background: #f0f2f5;
  padding: 24px;
  min-height: calc(100vh - 64px);
}

.main-content {
  min-height: 100%;
}

/* 路由过渡动画 */
.fade-transform-enter-active,
.fade-transform-leave-active {
  transition: all 0.3s;
}

.fade-transform-enter-from {
  opacity: 0;
  transform: translateX(30px);
}

.fade-transform-leave-to {
  opacity: 0;
  transform: translateX(-30px);
}

/* 响应式优化 */
@media (max-width: 768px) {
  .layout-header {
    padding: 0 16px;
  }
  
  .title {
    font-size: 18px;
  }
  
  .admin-tag {
    display: none;
  }
  
  .layout-aside {
    width: 180px !important;
  }
}
</style>
