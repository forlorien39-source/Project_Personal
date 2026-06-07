<template>
  <div class="student-layout">
    <el-container>
      <!-- 头部导航 -->
      <el-header class="layout-header">
        <div class="header-left">
          <el-icon class="logo-icon"><School /></el-icon>
          <span class="title">自习室预约系统</span>
        </div>
        <div class="header-right">
          <span class="welcome">欢迎，{{ user.name || user.username }}</span>
          <el-button type="danger" plain @click="handleLogout">退出登录</el-button>
        </div>
      </el-header>
      
      <el-container>
        <!-- 侧边栏 -->
        <el-aside width="200px" class="layout-aside">
          <el-menu
            :default-active="activeMenu"
            router
            class="el-menu-vertical"
          >
            <el-menu-item index="/student/seats">
              <el-icon><Location /></el-icon>
              <span>座位查询</span>
            </el-menu-item>
            <el-menu-item index="/student/bookings">
              <el-icon><Tickets /></el-icon>
              <span>我的预约</span>
            </el-menu-item>
            <el-menu-item index="/student/profile">
              <el-icon><User /></el-icon>
              <span>个人中心</span>
            </el-menu-item>
          </el-menu>
        </el-aside>
        
        <!-- 主内容区 -->
        <el-main class="layout-main">
          <router-view />
        </el-main>
      </el-container>
    </el-container>
  </div>
</template>

<script>
import { ref, computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessageBox } from 'element-plus'

export default {
  name: 'StudentLayout',
  setup() {
    const router = useRouter()
    const route = useRoute()
    
    const user = ref(JSON.parse(localStorage.getItem('user') || '{}'))
    const activeMenu = computed(() => route.path)
    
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
    
    return {
      user,
      activeMenu,
      handleLogout
    }
  }
}
</script>

<style scoped>
.student-layout {
  width: 100%;
  min-height: 100vh;
}

.el-container {
  min-height: 100vh;
}

.layout-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.header-left {
  display: flex;
  align-items: center;
}

.logo-icon {
  font-size: 28px;
  margin-right: 10px;
}

.title {
  font-size: 20px;
  font-weight: bold;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 15px;
}

.welcome {
  font-size: 14px;
}

.layout-aside {
  background: #fff;
  box-shadow: 2px 0 8px rgba(0, 0, 0, 0.05);
}

.el-menu-vertical {
  border-right: none;
  padding-top: 10px;
}

.layout-main {
  background: #f5f7fa;
  padding: 20px;
}
</style>
