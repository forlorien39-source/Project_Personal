<template>
  <div class="checkin-page">
    <el-card v-loading="loading" class="checkin-card">
      <template #header>
        <div class="card-header">
          <h2>
            <el-icon class="header-icon"><QrCode /></el-icon>
            座位签到
          </h2>
        </div>
      </template>
      
      <!-- 座位信息展示 -->
      <div v-if="seatInfo" class="seat-info-section">
        <div class="seat-card">
          <div class="seat-header">
            <el-icon class="seat-icon"><Grid /></el-icon>
            <div class="seat-details">
              <div class="seat-number">座位号：{{ seatInfo.seat_number }}</div>
              <div class="room-name">{{ seatInfo.study_room_name }}</div>
            </div>
          </div>
        </div>
      </div>
      
      <!-- 位置获取提示 -->
      <div v-if="seatInfo" class="location-section">
        <el-alert
          v-if="locationStatus === 'requesting'"
          title="正在获取您的位置信息..."
          type="info"
          :closable="false"
          style="margin-bottom: 16px"
        />
        <el-alert
          v-else-if="locationStatus === 'success'"
          :title="`位置已获取：距离自习室约${distance ? distance.toFixed(0) : '未知'}米`"
          type="success"
          :closable="false"
          style="margin-bottom: 16px"
        />
        <el-alert
          v-else-if="locationStatus === 'error'"
          title="无法获取位置信息，签到将被标记为可疑签到"
          type="warning"
          :closable="false"
          style="margin-bottom: 16px"
        />
        <el-alert
          v-else
          title="请允许浏览器获取您的位置信息，以确保签到安全"
          type="info"
          :closable="false"
          style="margin-bottom: 16px"
        />
      </div>
      
      <!-- 预约信息展示 -->
      <div v-if="bookingInfo && seatInfo" class="booking-info-section">
        <el-descriptions :column="1" border>
          <el-descriptions-item label="预约日期">
            {{ formatDate(bookingInfo.booking_date) }}
          </el-descriptions-item>
          <el-descriptions-item label="预约时间">
            {{ bookingInfo.start_time }} - {{ bookingInfo.end_time }}
          </el-descriptions-item>
          <el-descriptions-item label="状态">
            <el-tag type="warning">待签到</el-tag>
          </el-descriptions-item>
        </el-descriptions>
      </div>
      
      <!-- 错误状态 -->
      <div v-if="!seatInfo && !loading" class="error-state">
        <el-result
          icon="error"
          title="座位信息无效"
          sub-title="请检查二维码是否正确，或联系管理员"
        >
          <template #extra>
            <el-button type="primary" @click="goToSeats">
              返回座位查询
            </el-button>
          </template>
        </el-result>
      </div>
      
      <!-- 无预约状态 -->
      <div v-if="seatInfo && !bookingInfo && !loading" class="no-booking-state">
        <el-result
          icon="warning"
          title="暂无待签到预约"
          sub-title="您今天没有该座位的待签到预约"
        >
          <template #extra>
            <el-button type="primary" @click="goToBookings">
              查看我的预约
            </el-button>
          </template>
        </el-result>
      </div>
      
      <template #footer v-if="seatInfo && bookingInfo">
        <el-button @click="goBack">取消</el-button>
        <el-button 
          type="primary" 
          @click="handleCheckIn" 
          :loading="submitting"
          :disabled="locationStatus === 'requesting'"
        >
          {{ locationStatus === 'requesting' ? '获取位置中...' : '确认签到' }}
        </el-button>
      </template>
    </el-card>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { QrCode, Grid } from '@element-plus/icons-vue'
import { getSeatDetail, checkInBySeat } from '@/api'

export default {
  name: 'CheckIn',
  components: { QrCode, Grid },
  setup() {
    const route = useRoute()
    const router = useRouter()
    const loading = ref(false)
    const submitting = ref(false)
    const seatInfo = ref(null)
    const bookingInfo = ref(null)
    const locationStatus = ref('idle') // idle, requesting, success, error
    const userLocation = ref(null)
    const distance = ref(null)
    
    // 从URL参数获取座位ID
    const seatId = route.query.seat_id
    
    // 获取用户位置
    const getLocation = () => {
      if (!navigator.geolocation) {
        locationStatus.value = 'error'
        return Promise.resolve(null)
      }
      
      locationStatus.value = 'requesting'
      
      return new Promise((resolve) => {
        navigator.geolocation.getCurrentPosition(
          (position) => {
            const location = {
              latitude: position.coords.latitude,
              longitude: position.coords.longitude,
              accuracy: position.coords.accuracy
            }
            userLocation.value = location
            locationStatus.value = 'success'
            resolve(location)
          },
          (error) => {
            console.error('获取位置失败:', error)
            locationStatus.value = 'error'
            resolve(null)
          },
          {
            enableHighAccuracy: true,
            timeout: 10000,
            maximumAge: 0
          }
        )
      })
    }
    
    // 加载座位信息
    const loadSeatInfo = async () => {
      if (!seatId) {
        ElMessage.error('缺少座位信息')
        return
      }
      
      loading.value = true
      try {
        // 调用API获取座位详情
        const res = await getSeatDetail(seatId)
        seatInfo.value = {
          id: res.data.id,
          seat_number: res.data.seat_number,
          study_room_name: res.data.study_room_name || '未知自习室',
          study_room: res.data.study_room
        }
        
        // 自动获取位置
        await getLocation()
      } catch (error) {
        console.error('加载座位信息失败:', error)
        
        let errorMessage = '座位信息加载失败'
        if (error.response) {
          const status = error.response.status
          const data = error.response.data
          
          if (status === 404) {
            errorMessage = '座位不存在，请检查二维码是否正确'
          } else if (status === 403) {
            errorMessage = '无权限访问该座位信息'
          } else if (status === 401) {
            errorMessage = '访问被拒绝，请刷新页面重试'
          } else if (data && data.message) {
            errorMessage = data.message
          } else {
            errorMessage = `请求失败 (${status})`
          }
        } else if (error.request) {
          errorMessage = '网络连接失败，请检查网络连接'
        } else {
          errorMessage = error.message || '座位信息加载失败'
        }
        
        ElMessage.error(errorMessage)
      } finally {
        loading.value = false
      }
    }
    
    // 检查是否有待签到预约
    const checkBooking = async () => {
      // 这个信息会在签到API中验证，这里只是展示提示
      bookingInfo.value = {
        booking_date: new Date().toISOString().split('T')[0],
        start_time: '--',
        end_time: '--'
      }
    }
    
    // 格式化日期
    const formatDate = (dateStr) => {
      if (!dateStr) return '--'
      const date = new Date(dateStr)
      return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')}`
    }
    
    // 提交签到
    const handleCheckIn = async () => {
      // 检查是否已登录
      const token = localStorage.getItem('token')
      if (!token) {
        ElMessage.warning('请先登录后再进行签到')
        sessionStorage.setItem('redirectAfterLogin', route.fullPath)
        router.push('/login')
        return
      }
      
      submitting.value = true
      try {
        const data = {
          latitude: userLocation.value?.latitude,
          longitude: userLocation.value?.longitude
        }
        
        const res = await checkInBySeat(seatId, data)
        ElMessage.success(res.message || '签到成功')
        
        // 延迟跳转，让用户看到成功消息
        setTimeout(() => {
          router.push('/student/bookings')
        }, 1500)
      } catch (error) {
        console.error('签到失败:', error)
        
        let errorMessage = '签到失败'
        if (error.response) {
          const data = error.response.data
          if (data && data.message) {
            errorMessage = data.message
          } else {
            errorMessage = `签到失败 (${error.response.status})`
          }
        } else if (error.request) {
          errorMessage = '网络连接失败，请检查网络连接'
        } else {
          errorMessage = error.message || '签到失败'
        }
        
        ElMessage.error(errorMessage)
        
        // 如果是401错误，说明token过期，跳转到登录页
        if (error.response && error.response.status === 401) {
          ElMessage.warning('登录已过期，请重新登录')
          sessionStorage.setItem('redirectAfterLogin', route.fullPath)
          router.push('/login')
        }
      } finally {
        submitting.value = false
      }
    }
    
    // 返回
    const goBack = () => {
      router.push('/student/bookings')
    }
    
    const goToSeats = () => {
      router.push('/student/seats')
    }
    
    const goToBookings = () => {
      router.push('/student/bookings')
    }
    
    onMounted(async () => {
      await loadSeatInfo()
      await checkBooking()
    })
    
    return {
      QrCode,
      Grid,
      loading,
      submitting,
      seatInfo,
      bookingInfo,
      locationStatus,
      distance,
      formatDate,
      handleCheckIn,
      goBack,
      goToSeats,
      goToBookings
    }
  }
}
</script>

<style scoped>
.checkin-page {
  width: 100%;
  max-width: 600px;
  margin: 0 auto;
  padding: 20px;
}

.checkin-card {
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
}

.card-header {
  display: flex;
  align-items: center;
  gap: 10px;
}

.card-header h2 {
  margin: 0;
  font-size: 20px;
  font-weight: 600;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.header-icon {
  font-size: 24px;
  color: #667eea;
}

.seat-info-section {
  margin-bottom: 24px;
}

.seat-card {
  padding: 16px;
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.05) 0%, rgba(118, 75, 162, 0.05) 100%);
  border-radius: 8px;
  border: 1px solid rgba(102, 126, 234, 0.1);
}

.seat-header {
  display: flex;
  align-items: center;
  gap: 12px;
}

.seat-icon {
  font-size: 32px;
  color: #667eea;
}

.seat-details {
  flex: 1;
}

.seat-number {
  font-size: 18px;
  font-weight: 700;
  color: #303133;
  margin-bottom: 4px;
}

.room-name {
  font-size: 14px;
  color: #909399;
}

.location-section {
  margin-bottom: 24px;
}

.booking-info-section {
  margin-bottom: 24px;
}

.error-state,
.no-booking-state {
  padding: 40px 20px;
}
</style>



