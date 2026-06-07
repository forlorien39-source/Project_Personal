<template>
  <div class="bookings-page">
    <div class="page-header">
      <h1 class="page-title">
        <el-icon class="title-icon"><Calendar /></el-icon>
        我的预约
      </h1>
      <div class="header-stats" v-if="bookings.length > 0">
        <span class="stat-item">共 {{ bookings.length }} 条记录</span>
      </div>
    </div>

    <div class="tabs-container">
      <el-tabs v-model="activeTab" @tab-click="loadBookings" class="custom-tabs">
        <el-tab-pane name="pending">
          <template #label>
            <span class="tab-label">
              <el-icon><Clock /></el-icon>
              <span>待签到</span>
            </span>
          </template>
        </el-tab-pane>
        <el-tab-pane name="confirmed">
          <template #label>
            <span class="tab-label">
              <el-icon><CircleCheck /></el-icon>
              <span>已签到</span>
            </span>
          </template>
        </el-tab-pane>
        <el-tab-pane name="completed">
          <template #label>
            <span class="tab-label">
              <el-icon><Finished /></el-icon>
              <span>已完成</span>
            </span>
          </template>
        </el-tab-pane>
        <el-tab-pane name="cancelled">
          <template #label>
            <span class="tab-label">
              <el-icon><Close /></el-icon>
              <span>已取消</span>
            </span>
          </template>
        </el-tab-pane>
      </el-tabs>
    </div>

    <div class="bookings-container" v-loading="loading">
      <div v-if="bookings.length === 0 && !loading" class="empty-state">
        <el-empty description="暂无预约记录" :image-size="120" />
      </div>
      
      <div v-else class="bookings-grid">
        <div
          v-for="booking in bookings"
          :key="booking.id"
          class="booking-card"
          :class="getStatusClass(booking.status, booking.is_temp_leave)"
        >
          <div class="card-header">
            <div class="seat-info">
              <div class="seat-number">
                <el-icon class="seat-icon"><Grid /></el-icon>
                <span class="seat-text">{{ booking.seat_number }}</span>
              </div>
              <div class="room-name">{{ booking.study_room_name }}</div>
            </div>
            <div class="status-badge" :class="getStatusBadgeClass(booking.status, booking.is_temp_leave)">
              <el-icon class="status-icon">
                <Clock v-if="booking.status === 'pending'" />
                <CircleCheck v-else-if="booking.status === 'confirmed' && !booking.is_temp_leave" />
                <Warning v-else-if="booking.status === 'confirmed' && booking.is_temp_leave" />
                <Finished v-else-if="booking.status === 'completed'" />
                <Close v-else-if="booking.status === 'cancelled'" />
              </el-icon>
              <span>{{ getStatusText(booking.status, booking.is_temp_leave) }}</span>
            </div>
          </div>

          <div class="card-body">
            <div class="info-row">
              <div class="info-item">
                <el-icon class="info-icon"><Calendar /></el-icon>
                <span class="info-label">日期</span>
                <span class="info-value">{{ booking.booking_date }}</span>
              </div>
              <div class="info-item">
                <el-icon class="info-icon"><Clock /></el-icon>
                <span class="info-label">时间</span>
                <span class="info-value">{{ booking.start_time }} - {{ booking.end_time }}</span>
              </div>
            </div>
          </div>

          <div class="card-footer">
            <div class="action-buttons">
              <el-button
                v-if="booking.status === 'pending'"
                type="primary"
                size="small"
                :icon="CircleCheck"
                @click="handleCheckIn(booking)"
                class="action-btn"
              >
                签到
              </el-button>
              <el-button
                v-if="booking.status === 'pending'"
                type="danger"
                size="small"
                :icon="Close"
                @click="handleCancel(booking)"
                class="action-btn"
                plain
              >
                取消
              </el-button>
              <el-button
                v-if="booking.status === 'confirmed' && !booking.is_temp_leave"
                type="warning"
                size="small"
                :icon="Timer"
                @click="handleTempLeave(booking)"
                class="action-btn"
                plain
              >
                临时离开
              </el-button>
              <el-button
                v-if="booking.status === 'confirmed' && !booking.is_temp_leave"
                type="success"
                size="small"
                :icon="Finished"
                @click="handleCheckOut(booking)"
                :disabled="!canCheckOut(booking)"
                class="action-btn"
              >
                {{ canCheckOut(booking) ? '签退' : `签退（${getCheckOutWaitTime(booking)}）` }}
              </el-button>
              <div v-if="booking.status === 'confirmed' && !booking.is_temp_leave && !canCheckOut(booking)" class="checkout-tip">
                <el-icon><Warning /></el-icon>
                <span>只能在预约结束前15分钟内签退</span>
              </div>
              <el-button
                v-if="booking.status === 'confirmed' && booking.is_temp_leave"
                type="primary"
                size="small"
                :icon="Refresh"
                @click="handleContinueUse(booking)"
                class="action-btn"
              >
                继续使用
              </el-button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  Calendar,
  Clock,
  CircleCheck,
  Finished,
  Close,
  Grid,
  Warning,
  Timer,
  Refresh
} from '@element-plus/icons-vue'
import { getBookings, checkInBooking, checkOutBooking, cancelBooking, tempLeaveBooking, continueUseBooking, getSystemConfig } from '@/api'

export default {
  name: 'StudentBookings',
  components: {
    Calendar,
    Clock,
    CircleCheck,
    Finished,
    Close,
    Grid,
    Warning,
    Timer,
    Refresh
  },
  setup() {
    const loading = ref(false)
    const activeTab = ref('pending')
    const bookings = ref([])
    const tempLeaveLimit = ref(1) // 临时离开次数限制
    
    // 加载系统配置
    const loadSystemConfig = async () => {
      try {
        const res = await getSystemConfig()
        const configs = res.data
        const limitConfig = configs.find(c => c.key === 'temp_leave_limit')
        if (limitConfig) {
          tempLeaveLimit.value = parseInt(limitConfig.value)
        }
      } catch (error) {
        console.error('加载系统配置失败:', error)
      }
    }
    
    // 加载预约列表
    const loadBookings = async () => {
      loading.value = true
      try {
        const res = await getBookings({ status: activeTab.value })
        bookings.value = res.data
      } catch (error) {
        console.error('加载预约失败:', error)
      } finally {
        loading.value = false
      }
    }
    
    // 签到
    const handleCheckIn = async (booking) => {
      try {
        const res = await checkInBooking(booking.id)
        // 显示后端返回的消息（包含信用分增加信息）
        ElMessage.success(res.message || '签到成功')
        loadBookings()
      } catch (error) {
        console.error('签到失败:', error)
      }
    }
    
    // 签退
    const handleCheckOut = async (booking) => {
      ElMessageBox.confirm('确定要签退吗？', '提示', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'info'
      }).then(async () => {
        try {
          await checkOutBooking(booking.id)
          ElMessage.success('签退成功')
          loadBookings()
        } catch (error) {
          console.error('签退失败:', error)
        }
      })
    }
    
    // 取消预约
    const handleCancel = async (booking) => {
      ElMessageBox.confirm('确定要取消这个预约吗？', '提示', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }).then(async () => {
        try {
          await cancelBooking(booking.id)
          ElMessage.success('取消成功')
          loadBookings()
        } catch (error) {
          console.error('取消失败:', error)
        }
      })
    }
    
    // 临时离开
    const handleTempLeave = async (booking) => {
      const remainingTimes = tempLeaveLimit.value - booking.temp_leave_count
      ElMessageBox.confirm(
        `每次使用座位只能申请${tempLeaveLimit.value}次临时离开，您还可以申请${remainingTimes}次。\n\n临时离开后，请在15分钟内返回并点击“继续使用”，否则将扣除10分信用分。`, 
        '临时离开确认', 
        {
          confirmButtonText: '确认离开',
          cancelButtonText: '取消',
          type: 'warning',
          dangerouslyUseHTMLString: false
        }
      ).then(async () => {
        try {
          await tempLeaveBooking(booking.id)
          ElMessage.success('临时离开申请成功')
          loadBookings()
        } catch (error) {
          console.error('临时离开失败:', error)
        }
      }).catch(() => {})
    }
    
    // 继续使用
    const handleContinueUse = async (booking) => {
      try {
        await continueUseBooking(booking.id)
        ElMessage.success('欢迎回来')
        loadBookings()
      } catch (error) {
        console.error('继续使用失败:', error)
      }
    }
    
    // 获取状态文本
    const getStatusText = (status, isTempLeave) => {
      if (status === 'pending') return '待签到'
      if (status === 'confirmed' && isTempLeave) return '临时离开'
      if (status === 'confirmed') return '已签到'
      if (status === 'completed') return '已完成'
      if (status === 'cancelled') return '已取消'
      return '违规'
    }
    
    // 获取状态徽章样式类
    const getStatusBadgeClass = (status, isTempLeave) => {
      if (status === 'pending') return 'badge-warning'
      if (status === 'confirmed' && isTempLeave) return 'badge-warning'
      if (status === 'confirmed') return 'badge-success'
      if (status === 'completed') return 'badge-info'
      if (status === 'cancelled') return 'badge-info'
      return 'badge-danger'
    }
    
    // 获取卡片样式类
    const getStatusClass = (status, isTempLeave) => {
      if (status === 'pending') return 'card-pending'
      if (status === 'confirmed' && isTempLeave) return 'card-temp-leave'
      if (status === 'confirmed') return 'card-confirmed'
      if (status === 'completed') return 'card-completed'
      if (status === 'cancelled') return 'card-cancelled'
      return 'card-violation'
    }
    
    // 判断是否可以签退（最后15分钟内）
    const canCheckOut = (booking) => {
      if (booking.status !== 'confirmed') return false
      
      const now = new Date()
      const bookingDate = new Date(booking.booking_date)
      const endTime = new Date(`${bookingDate.toDateString()} ${booking.end_time}`)
      
      // 距离结束时间的分钟数
      const minutesToEnd = Math.floor((endTime - now) / (1000 * 60))
      
      return minutesToEnd <= 15
    }
    
    // 获取等待签退的时间
    const getCheckOutWaitTime = (booking) => {
      const now = new Date()
      const bookingDate = new Date(booking.booking_date)
      const endTime = new Date(`${bookingDate.toDateString()} ${booking.end_time}`)
      
      // 距离结束时间的分钟数
      const minutesToEnd = Math.floor((endTime - now) / (1000 * 60))
      
      if (minutesToEnd <= 15) return ''
      
      const waitMinutes = minutesToEnd - 15
      if (waitMinutes >= 60) {
        const hours = Math.floor(waitMinutes / 60)
        const mins = waitMinutes % 60
        return mins > 0 ? `还需等待${hours}小时${mins}分钟` : `还需等待${hours}小时`
      }
      return `还需等待${waitMinutes}分钟`
    }

    onMounted(() => {
      loadSystemConfig()
      loadBookings()
    })
    
    return {
      Calendar,
      Clock,
      CircleCheck,
      Finished,
      Close,
      Grid,
      Warning,
      Timer,
      Refresh,
      loading,
      activeTab,
      bookings,
      tempLeaveLimit,
      loadBookings,
      handleCheckIn,
      handleCheckOut,
      handleCancel,
      handleTempLeave,
      handleContinueUse,
      getStatusText,
      getStatusBadgeClass,
      getStatusClass,
      canCheckOut,
      getCheckOutWaitTime
    }
  }
}
</script>

<style scoped>
.bookings-page {
  width: 100%;
  padding: 0;
}

/* 页面头部 */
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
  padding-bottom: 16px;
  border-bottom: 2px solid rgba(102, 126, 234, 0.1);
}

.page-title {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 24px;
  font-weight: 700;
  margin: 0;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.title-icon {
  font-size: 28px;
  color: #667eea;
}

.header-stats {
  display: flex;
  gap: 16px;
}

.stat-item {
  font-size: 14px;
  color: #606266;
  padding: 6px 12px;
  background: rgba(102, 126, 234, 0.05);
  border-radius: 6px;
}

/* 标签页 */
.tabs-container {
  margin-bottom: 20px;
}

.custom-tabs :deep(.el-tabs__header) {
  margin: 0;
  border-bottom: 1px solid rgba(102, 126, 234, 0.1);
}

.custom-tabs :deep(.el-tabs__nav-wrap::after) {
  display: none;
}

.custom-tabs :deep(.el-tabs__item) {
  padding: 0 20px;
  height: 48px;
  line-height: 48px;
  font-size: 14px;
  font-weight: 500;
  color: #606266;
  transition: all 0.3s;
}

.custom-tabs :deep(.el-tabs__item:hover) {
  color: #667eea;
}

.custom-tabs :deep(.el-tabs__item.is-active) {
  color: #667eea;
  font-weight: 600;
}

.custom-tabs :deep(.el-tabs__active-bar) {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  height: 3px;
}

.tab-label {
  display: flex;
  align-items: center;
  gap: 6px;
}

.tab-label .el-icon {
  font-size: 16px;
}

/* 预约容器 */
.bookings-container {
  min-height: 400px;
}

.empty-state {
  padding: 60px 20px;
}

/* 预约卡片网格 */
.bookings-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(360px, 1fr));
  gap: 16px;
}

/* 预约卡片 */
.booking-card {
  background: white;
  border-radius: 12px;
  padding: 16px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  transition: all 0.3s ease;
  border: 1px solid rgba(102, 126, 234, 0.1);
  position: relative;
  overflow: hidden;
}

.booking-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  width: 4px;
  height: 100%;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  opacity: 0;
  transition: opacity 0.3s;
}

.booking-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(102, 126, 234, 0.15);
  border-color: rgba(102, 126, 234, 0.3);
}

.booking-card:hover::before {
  opacity: 1;
}

.card-pending::before {
  background: linear-gradient(135deg, #e6a23c 0%, #f5a623 100%);
}

.card-pending:hover::before {
  opacity: 1;
}

.card-confirmed::before {
  background: linear-gradient(135deg, #67c23a 0%, #85ce61 100%);
}

.card-confirmed:hover::before {
  opacity: 1;
}

.card-temp-leave::before {
  background: linear-gradient(135deg, #e6a23c 0%, #f5a623 100%);
}

.card-temp-leave:hover::before {
  opacity: 1;
}

.card-completed::before {
  background: linear-gradient(135deg, #909399 0%, #b1b3b8 100%);
}

.card-completed:hover::before {
  opacity: 1;
}

.card-cancelled::before {
  background: linear-gradient(135deg, #909399 0%, #b1b3b8 100%);
}

.card-cancelled:hover::before {
  opacity: 1;
}

/* 卡片头部 */
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 14px;
  padding-bottom: 12px;
  border-bottom: 1px solid rgba(102, 126, 234, 0.08);
}

.seat-info {
  flex: 1;
}

.seat-number {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 6px;
}

.seat-icon {
  font-size: 20px;
  color: #667eea;
}

.seat-text {
  font-size: 20px;
  font-weight: 700;
  color: #303133;
  letter-spacing: 0.5px;
}

.room-name {
  font-size: 13px;
  color: #909399;
  margin-left: 28px;
}

.status-badge {
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 4px 10px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 500;
  white-space: nowrap;
}

.status-icon {
  font-size: 14px;
}

.badge-warning {
  background: rgba(230, 162, 60, 0.1);
  color: #e6a23c;
}

.badge-success {
  background: rgba(103, 194, 58, 0.1);
  color: #67c23a;
}

.badge-info {
  background: rgba(144, 147, 153, 0.1);
  color: #909399;
}

.badge-danger {
  background: rgba(245, 108, 108, 0.1);
  color: #f56c6c;
}

/* 卡片主体 */
.card-body {
  margin-bottom: 14px;
}

.info-row {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.info-item {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
}

.info-icon {
  font-size: 16px;
  color: #909399;
  flex-shrink: 0;
}

.info-label {
  color: #909399;
  min-width: 40px;
}

.info-value {
  color: #303133;
  font-weight: 500;
  flex: 1;
}

/* 卡片底部 */
.card-footer {
  padding-top: 12px;
  border-top: 1px solid rgba(102, 126, 234, 0.08);
}

.action-buttons {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.action-btn {
  flex: 1;
  min-width: 80px;
  font-size: 12px;
  padding: 8px 12px;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .bookings-grid {
    grid-template-columns: 1fr;
  }
  
  .page-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 12px;
  }
  
  .page-title {
    font-size: 20px;
  }
}

@media (min-width: 1200px) {
  .bookings-grid {
    grid-template-columns: repeat(3, 1fr);
  }
}
</style>
