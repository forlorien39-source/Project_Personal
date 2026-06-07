<template>
  <div class="login-container" :class="{ 'show-form': showLoginForm }">
    <!-- 背景装饰 -->
    <div class="background-decoration" :class="{ 'blurred': showLoginForm }">
      <div class="shape shape-1"></div>
      <div class="shape shape-2"></div>
      <div class="shape shape-3"></div>
      <div class="particles">
        <div v-for="i in 20" :key="i" class="particle" :style="getParticleStyle(i)"></div>
      </div>
    </div>

    <!-- 全屏欢迎页 -->
    <div class="welcome-screen" :class="{ 'fade-out': showLoginForm }">
      <div class="welcome-content">
        <div class="logo-section">
          <div class="logo-icon">
            <el-icon :size="100"><School /></el-icon>
          </div>
          <h1 class="system-title">校园自习室预约系统</h1>
          <p class="system-subtitle">Campus Study Room Booking System</p>
        </div>
        
        <div class="features">
          <div class="feature-item" v-for="(feature, index) in features" :key="index">
            <div class="feature-icon">
              <el-icon :size="32"><component :is="feature.icon" /></el-icon>
            </div>
            <div class="feature-text">
              <h3>{{ feature.title }}</h3>
              <p>{{ feature.desc }}</p>
            </div>
          </div>
        </div>

        <div class="scroll-hint">
          <div class="scroll-icon">
            <el-icon :size="24"><ArrowDown /></el-icon>
          </div>
          <p>滚动鼠标滚轮以登录</p>
        </div>
      </div>
    </div>

    <!-- 登录表单区域 -->
    <div class="login-form-wrapper" :class="{ 'slide-up': showLoginForm }">
      <div class="login-box">
        <div class="login-header">
          <div class="header-icon">
            <el-icon :size="42"><School /></el-icon>
          </div>
          <h2 class="login-title">欢迎回来</h2>
          <p class="login-subtitle">登录校园自习室预约系统</p>
        </div>
        
        <el-form 
          :model="loginForm" 
          :rules="rules" 
          ref="loginFormRef" 
          class="login-form"
          @keyup.enter="handleLogin"
        >
          <el-form-item prop="username" class="form-item-spacing">
            <label class="input-label">
              <el-icon class="label-icon"><User /></el-icon>
              <span>用户名</span>
            </label>
            <el-input
              v-model="loginForm.username"
              placeholder="请输入用户名或学号"
              size="large"
              class="modern-input"
              clearable
            >
              <template #prefix>
                <el-icon class="input-icon"><User /></el-icon>
              </template>
            </el-input>
          </el-form-item>
          
          <el-form-item prop="password" class="form-item-spacing">
            <label class="input-label">
              <el-icon class="label-icon"><Lock /></el-icon>
              <span>密码</span>
            </label>
            <el-input
              v-model="loginForm.password"
              type="password"
              placeholder="请输入密码"
              size="large"
              show-password
              class="modern-input"
            >
              <template #prefix>
                <el-icon class="input-icon"><Lock /></el-icon>
              </template>
            </el-input>
          </el-form-item>

          <div class="form-options">
            <el-checkbox v-model="rememberMe">记住我</el-checkbox>
          </div>
          
          <el-form-item class="login-button-wrapper">
            <el-button
              type="primary"
              size="large"
              class="login-button"
              :loading="loading"
              @click="handleLogin"
            >
              <span v-if="!loading">登录</span>
              <span v-else>登录中...</span>
            </el-button>
          </el-form-item>
        </el-form>

        <!-- 返回按钮 -->
        <div class="back-button" @click="hideLoginForm">
          <el-icon :size="16"><ArrowUp /></el-icon>
          <span>返回欢迎页</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, reactive, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { 
  School, 
  User, 
  Lock, 
  Setting,
  Clock,
  Location,
  CircleCheck,
  ArrowDown,
  ArrowUp
} from '@element-plus/icons-vue'
import { login } from '@/api'

export default {
  name: 'Login',
  components: {
    School,
    User,
    Lock,
    Setting,
    Clock,
    Location,
    CircleCheck,
    ArrowDown,
    ArrowUp
  },
  setup() {
    const router = useRouter()
    const loginFormRef = ref(null)
    const loading = ref(false)
    const rememberMe = ref(false)
    const showLoginForm = ref(false)
    
    const loginForm = ref({
      username: '',
      password: ''
    })
    
    const rules = {
      username: [
        { required: true, message: '请输入用户名', trigger: 'blur' }
      ],
      password: [
        { required: true, message: '请输入密码', trigger: 'blur' },
        { min: 6, message: '密码长度不能少于6位', trigger: 'blur' }
      ]
    }

    // 系统特性
    const features = reactive([
      {
        icon: 'Clock',
        title: '快速预约',
        desc: '在线实时预约座位，方便快捷'
      },
      {
        icon: 'Location',
        title: '智能管理',
        desc: '多自习室多座位智能分配'
      },
      {
        icon: 'CircleCheck',
        title: '信用系统',
        desc: '科学的信用分管理机制'
      }
    ])

    // 粒子样式
    const getParticleStyle = (index) => {
      const size = Math.random() * 4 + 2
      const left = Math.random() * 100
      const duration = Math.random() * 20 + 10
      const delay = Math.random() * 5
      
      return {
        width: `${size}px`,
        height: `${size}px`,
        left: `${left}%`,
        animationDuration: `${duration}s`,
        animationDelay: `${delay}s`
      }
    }

    // 滚轮事件处理
    const handleWheel = (e) => {
      if (!showLoginForm.value && e.deltaY > 0) {
        // 向下滚动，显示登录表单
        showLoginForm.value = true
      }
    }

    // 隐藏登录表单
    const hideLoginForm = () => {
      showLoginForm.value = false
    }
    
    const handleLogin = async () => {
      if (!loginFormRef.value) return
      
      await loginFormRef.value.validate((valid) => {
        if (valid) {
          loading.value = true
          
          login(loginForm.value)
            .then(res => {
              ElMessage.success(res.message || '登录成功')
              
              // 保存 token 和用户信息
              localStorage.setItem('token', res.data.token)
              localStorage.setItem('user', JSON.stringify(res.data.user))
              
              // 根据角色跳转
              if (res.data.user.role === 'admin') {
                router.push('/admin')
              } else {
                router.push('/student')
              }
            })
            .catch(() => {
              loading.value = false
            })
            .finally(() => {
              loading.value = false
            })
        }
      })
    }

    // 挂载和卸载滚轮监听
    onMounted(() => {
      window.addEventListener('wheel', handleWheel, { passive: true })
    })

    onUnmounted(() => {
      window.removeEventListener('wheel', handleWheel)
    })
    
    return {
      loginFormRef,
      loginForm,
      rules,
      loading,
      rememberMe,
      showLoginForm,
      features,
      getParticleStyle,
      hideLoginForm,
      handleLogin
    }
  }
}
</script>

<style scoped>
/* 整体容器 */
.login-container {
  width: 100%;
  min-height: 100vh;
  position: relative;
  overflow: hidden;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

/* 背景装饰 */
.background-decoration {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  z-index: 0;
  pointer-events: none;
  transition: filter 1s ease;
}

.background-decoration.blurred {
  filter: blur(20px);
}

.shape {
  position: absolute;
  border-radius: 50%;
  filter: blur(60px);
  opacity: 0.3;
  animation: float 20s ease-in-out infinite;
}

.shape-1 {
  width: 500px;
  height: 500px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  top: -150px;
  left: -150px;
  animation-delay: 0s;
}

.shape-2 {
  width: 400px;
  height: 400px;
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
  bottom: -100px;
  right: 15%;
  animation-delay: 5s;
}

.shape-3 {
  width: 450px;
  height: 450px;
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
  top: 40%;
  right: -150px;
  animation-delay: 10s;
}

@keyframes float {
  0%, 100% {
    transform: translate(0, 0) rotate(0deg);
  }
  33% {
    transform: translate(40px, -40px) rotate(120deg);
  }
  66% {
    transform: translate(-30px, 30px) rotate(240deg);
  }
}

/* 粒子效果 */
.particles {
  position: absolute;
  width: 100%;
  height: 100%;
}

.particle {
  position: absolute;
  background: rgba(255, 255, 255, 0.4);
  border-radius: 50%;
  animation: rise linear infinite;
}

@keyframes rise {
  0% {
    bottom: -10px;
    opacity: 0;
  }
  50% {
    opacity: 1;
  }
  100% {
    bottom: 100%;
    opacity: 0;
  }
}

/* 全屏欢迎页 */
.welcome-screen {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1;
  opacity: 1;
  transition: opacity 0.8s ease, transform 0.8s ease;
}

.welcome-screen.fade-out {
  opacity: 0;
  transform: translateY(-50px);
  pointer-events: none;
}

.welcome-content {
  max-width: 700px;
  color: white;
  text-align: center;
  padding: 40px;
}

.logo-section {
  margin-bottom: 80px;
}

.logo-icon {
  width: 160px;
  height: 160px;
  margin: 0 auto 32px;
  background: rgba(255, 255, 255, 0.15);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  backdrop-filter: blur(10px);
  border: 4px solid rgba(255, 255, 255, 0.3);
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
  animation: pulse 4s ease-in-out infinite;
}

@keyframes pulse {
  0%, 100% {
    transform: scale(1);
    box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3), 0 0 0 0 rgba(255, 255, 255, 0.4);
  }
  50% {
    transform: scale(1.05);
    box-shadow: 0 25px 80px rgba(0, 0, 0, 0.4), 0 0 0 30px rgba(255, 255, 255, 0);
  }
}

.logo-icon .el-icon {
  color: white;
}

.system-title {
  font-size: 48px;
  font-weight: bold;
  margin: 0 0 16px 0;
  text-shadow: 3px 3px 6px rgba(0, 0, 0, 0.3);
  letter-spacing: 3px;
}

.system-subtitle {
  font-size: 18px;
  opacity: 0.95;
  margin: 0;
  letter-spacing: 2px;
  font-weight: 300;
}

.features {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 24px;
  margin: 60px 0;
}

.feature-item {
  padding: 32px 24px;
  background: rgba(255, 255, 255, 0.12);
  border-radius: 20px;
  backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.25);
  transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
  cursor: default;
}

.feature-item:hover {
  background: rgba(255, 255, 255, 0.18);
  transform: translateY(-8px);
  box-shadow: 0 12px 40px rgba(0, 0, 0, 0.25);
}

.feature-icon {
  width: 80px;
  height: 80px;
  margin: 0 auto 20px;
  background: rgba(255, 255, 255, 0.2);
  border-radius: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.feature-icon .el-icon {
  color: white;
}

.feature-text h3 {
  font-size: 20px;
  margin: 0 0 12px 0;
  font-weight: 600;
}

.feature-text p {
  font-size: 15px;
  margin: 0;
  opacity: 0.9;
  line-height: 1.6;
}

/* 滚动提示 */
.scroll-hint {
  margin-top: 80px;
  animation: bounce 2s ease-in-out infinite;
}

@keyframes bounce {
  0%, 20%, 50%, 80%, 100% {
    transform: translateY(0);
  }
  40% {
    transform: translateY(-20px);
  }
  60% {
    transform: translateY(-10px);
  }
}

.scroll-icon {
  width: 60px;
  height: 60px;
  margin: 0 auto 16px;
  background: rgba(255, 255, 255, 0.15);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 2px solid rgba(255, 255, 255, 0.3);
}

.scroll-icon .el-icon {
  color: white;
}

.scroll-hint p {
  font-size: 16px;
  margin: 0;
  opacity: 0.9;
}

/* 登录表单区域 */
.login-form-wrapper {
  position: absolute;
  bottom: 0;
  left: 0;
  width: 100%;
  height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(255, 255, 255, 0.98);
  backdrop-filter: blur(20px);
  z-index: 2;
  transform: translateY(100%);
  opacity: 0;
  transition: all 0.8s cubic-bezier(0.4, 0, 0.2, 1);
}

.login-form-wrapper.slide-up {
  transform: translateY(0);
  opacity: 1;
}

.login-box {
  width: 100%;
  max-width: 420px;
  padding: 40px 36px 36px 36px;
  animation: fadeInUp 0.6s ease 0.3s both;
}

@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(30px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.login-header {
  text-align: center;
  margin-bottom: 32px;
}

.header-icon {
  width: 70px;
  height: 70px;
  margin: 0 auto 20px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 20px;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 6px 20px rgba(102, 126, 234, 0.3);
  animation: iconFloat 3s ease-in-out infinite;
}

@keyframes iconFloat {
  0%, 100% {
    transform: translateY(0);
  }
  50% {
    transform: translateY(-6px);
  }
}

.header-icon .el-icon {
  color: white;
}

.login-title {
  font-size: 28px;
  font-weight: bold;
  color: #303133;
  margin: 0 0 8px 0;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.login-subtitle {
  font-size: 14px;
  color: #909399;
  margin: 0;
  font-weight: 500;
}

/* 表单样式 */
.login-form {
  margin-top: 32px;
}

.form-item-spacing {
  margin-bottom: 20px;
}

.form-item-spacing :deep(.el-form-item__content) {
  display: flex;
  flex-direction: column;
  align-items: stretch;
}

.input-label {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 14px;
  font-weight: 600;
  color: #606266;
  margin-bottom: 10px;
}

.label-icon {
  font-size: 16px;
  color: #667eea;
}

.modern-input {
  width: 100%;
  border-radius: 14px;
}

.modern-input :deep(.el-input__wrapper) {
  border-radius: 14px;
  padding: 14px 16px;
  background: #f8f9fa;
  border: 2px solid transparent;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
  transition: all 0.3s ease;
}

.modern-input :deep(.el-input__wrapper:hover) {
  background: #f0f2f5;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
}

.modern-input :deep(.el-input__wrapper.is-focus) {
  background: white;
  border-color: #667eea;
  box-shadow: 0 0 0 4px rgba(102, 126, 234, 0.1), 0 4px 16px rgba(102, 126, 234, 0.12);
}

.input-icon {
  color: #909399;
  font-size: 18px;
}

/* 表单选项 */
.form-options {
  margin: 18px 0 28px 0;
}

.form-options :deep(.el-checkbox__label) {
  font-size: 14px;
  font-weight: 500;
  color: #606266;
}

/* 登录按钮 */
.login-button-wrapper {
  margin-bottom: 0;
}

.login-button {
  width: 100%;
  height: 50px;
  border-radius: 14px;
  font-size: 16px;
  font-weight: 600;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
  transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
  box-shadow: 0 6px 20px rgba(102, 126, 234, 0.4);
  letter-spacing: 1px;
}

.login-button:hover {
  transform: translateY(-3px);
  box-shadow: 0 10px 28px rgba(102, 126, 234, 0.5);
}

.login-button:active {
  transform: translateY(-1px);
}



/* 返回按钮 */
.back-button {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  margin-top: 20px;
  padding: 12px;
  color: #909399;
  cursor: pointer;
  transition: all 0.3s ease;
  border-radius: 12px;
  font-size: 14px;
  font-weight: 500;
}

.back-button:hover {
  color: #667eea;
  background: rgba(102, 126, 234, 0.08);
}

.back-button .el-icon {
  transition: transform 0.3s ease;
}

.back-button:hover .el-icon {
  transform: translateY(-3px);
}

/* 响应式设计 */
@media (max-width: 768px) {
  .system-title {
    font-size: 36px;
  }
  
  .features {
    grid-template-columns: 1fr;
    gap: 16px;
    margin: 40px 0;
  }
  
  .login-box {
    padding: 32px 24px 24px 24px;
  }
  
  .header-icon {
    width: 60px;
    height: 60px;
  }
  
  .header-icon .el-icon {
    font-size: 32px;
  }
  
  .login-title {
    font-size: 24px;
  }
  
  .login-subtitle {
    font-size: 13px;
  }
  

}
</style>
