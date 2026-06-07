<template>
  <div class="page">
    <!-- 自习室拥挤度概览 -->
    <el-card shadow="hover" class="overview-card">
      <template #header>
        <div class="card-header">
          <span>自习室拥挤度概览</span>
          <el-button type="primary" :icon="Refresh" @click="loadStudyRooms">刷新</el-button>
        </div>
      </template>
      
      <el-row :gutter="20" v-loading="loading">
        <el-col :span="6" v-for="room in studyRooms" :key="room.id">
          <el-card shadow="hover" class="room-card" :class="getRoomCardClass(room)">
            <div class="room-header">
              <div class="room-name">{{ room.name }}</div>
              <div class="room-location">{{ room.building }} - {{ room.floor }}楼</div>
            </div>
            
            <div class="occupancy-info">
              <el-progress 
                :percentage="getOccupancyRate(room)" 
                :color="getProgressColor(room)"
                :stroke-width="12"
              />
              <div class="occupancy-text">
                <span class="label">拥挤度:</span>
                <span class="value" :style="{ color: getProgressColor(room) }">
                  {{ getOccupancyText(room) }}
                </span>
              </div>
              <div class="seat-stats">
                <div class="stat-item">
                  <span class="stat-label">总座位:</span>
                  <span class="stat-value">{{ room.total_seats }}</span>
                </div>
                <div class="stat-item">
                  <span class="stat-label">已占用:</span>
                  <span class="stat-value">{{ getOccupiedSeats(room) }}</span>
                </div>
                <div class="stat-item">
                  <span class="stat-label">空闲:</span>
                  <span class="stat-value">{{ room.real_available_seats !== undefined ? room.real_available_seats : room.available_seats }}</span>
                </div>
              </div>
            </div>
            
            <el-button 
              type="primary" 
              text 
              @click="viewRoomSeats(room)" 
              style="width: 100%; margin-top: 15px;"
            >
              查看座位详情
            </el-button>
          </el-card>
        </el-col>
      </el-row>
      
      <el-empty v-if="!loading && studyRooms.length === 0" description="暂无自习室数据" />
    </el-card>
    
    <!-- 座位详情对话框 -->
    <el-dialog 
      v-model="seatsDialogVisible" 
      :title="`${selectedRoom.name} - 座位详情`" 
      width="80%"
      top="5vh"
    >
      <div v-loading="seatsLoading">
        <div class="dialog-header">
          <el-tag :type="getCrowdLevelType(selectedRoom)" size="large">
            {{ getCrowdLevelText(selectedRoom) }}
          </el-tag>
        </div>
        
        <div class="seats-grid">
          <div
            v-for="seat in seats"
            :key="seat.id"
            class="seat-item"
            :class="{
              'seat-available': seat.is_active && seat.status === 'available', 
              'seat-occupied': seat.is_active && seat.status === 'occupied',
              'seat-temp-leave': seat.is_active && seat.status === 'temp_leave',
              'seat-disabled': !seat.is_active
            }"
            @click="handleEditSeatIcons(seat)"
          >
            <div class="seat-number">{{ seat.seat_number }}</div>
            <div class="seat-info">
              <el-icon v-if="seat.has_power"><Cpu /></el-icon>
              <el-icon v-if="seat.has_lamp"><Sunny /></el-icon>
            </div>
            <div class="seat-status">
              {{ !seat.is_active ? '已禁用' : (seat.status === 'available' ? '空闲' : (seat.status === 'temp_leave' ? '临时离开' : '已占用')) }}
            </div>
            <div class="seat-actions">
              <el-button 
                :type="seat.is_active ? 'warning' : 'success'" 
                size="small" 
                @click.stop="handleToggleSeatStatus(seat)"
                class="action-btn"
                :title="seat.is_active ? '禁用座位' : '启用座位'"
              >
                {{ seat.is_active ? '禁用' : '启用' }}
              </el-button>
              <el-button 
                type="primary" 
                size="small" 
                :icon="QrCode" 
                @click.stop="handleGenerateBookingQR(seat)"
                class="action-btn"
                circle
                title="预约二维码"
              />
              <el-button 
                type="success" 
                size="small" 
                :icon="Check" 
                @click.stop="handleGenerateCheckInQR(seat)"
                class="action-btn"
                circle
                title="签到二维码"
              />
            </div>
          </div>
        </div>
        
        <div class="seat-legend-admin">
          <div class="legend-item">
            <el-icon><Cpu /></el-icon>
            <span>有电源</span>
          </div>
          <div class="legend-item">
            <el-icon><Sunny /></el-icon>
            <span>有台灯</span>
          </div>
          <span class="legend-tip">点击座位卡片可编辑图标设置</span>
        </div>
      </div>
    </el-dialog>
    
    <!-- 二维码显示对话框 -->
    <el-dialog
      v-model="qrDialogVisible"
      :title="qrDialogTitle"
      width="400px"
      align-center
    >
      <div class="qr-dialog-content">
        <div class="qr-info">
          <p><strong>座位号：</strong>{{ qrSeatInfo.seat_number }}</p>
          <p><strong>自习室：</strong>{{ qrSeatInfo.study_room_name }}</p>
        </div>
        <div class="qr-code-wrapper" v-if="qrData">
          <canvas ref="qrCodeRef" class="qr-code"></canvas>
        </div>
        <div class="qr-url">
          <el-input 
            :value="qrData" 
            readonly 
            style="margin-top: 16px"
          >
            <template #append>
              <el-button @click="copyQRUrl">复制</el-button>
            </template>
          </el-input>
        </div>
        <div class="qr-actions">
          <el-button 
            type="primary" 
            :icon="Download" 
            @click="downloadQRCode"
            style="width: 100%; margin-top: 12px"
          >
            下载二维码
          </el-button>
        </div>
      </div>
    </el-dialog>
    
    <!-- 编辑座位图标对话框 -->
    <el-dialog
      v-model="editSeatDialogVisible"
      title="编辑座位图标"
      width="400px"
      align-center
    >
      <el-form :model="seatForm" label-width="100px">
        <el-form-item label="座位号">
          <el-input v-model="editingSeat.seat_number" disabled />
        </el-form-item>
        <el-form-item label="自习室">
          <el-input v-model="editingSeat.study_room_name" disabled />
        </el-form-item>
        <el-form-item label="图标设置">
          <el-checkbox v-model="seatForm.has_power" label="有电源" />
          <el-checkbox v-model="seatForm.has_lamp" label="有台灯" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="editSeatDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleUpdateSeatIcons" :loading="updatingSeat">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, onMounted, nextTick } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Refresh, Cpu, Sunny, QrCode, Check, Download } from '@element-plus/icons-vue'
import { getStudyRooms, getSeats, toggleSeatStatus, getSeatBookingQR, getSeatCheckInQR, updateSeat } from '@/api'
import QRCode from 'qrcode'

export default {
  name: 'AdminSeats',
  setup() {
    const loading = ref(false)
    const studyRooms = ref([])
    const seatsDialogVisible = ref(false)
    const seatsLoading = ref(false)
    const selectedRoom = ref({})
    const seats = ref([])
    
    // 二维码相关
    const qrDialogVisible = ref(false)
    const qrDialogTitle = ref('')
    const qrData = ref('')
    const qrSeatInfo = ref({})
    const qrCodeRef = ref(null)
    
    // 编辑座位图标相关
    const editSeatDialogVisible = ref(false)
    const editingSeat = ref({})
    const seatForm = ref({
      has_power: false,
      has_lamp: false
    })
    const updatingSeat = ref(false)
    
    // 加载自习室列表
    const loadStudyRooms = async () => {
      loading.value = true
      try {
        const res = await getStudyRooms()
        studyRooms.value = res.data
      } catch (error) {
        console.error('加载自习室失败:', error)
        ElMessage.error('加载自习室失败')
      } finally {
        loading.value = false
      }
    }
    
    // 查看座位详情
    const viewRoomSeats = async (room) => {
      selectedRoom.value = room
      seatsDialogVisible.value = true
      seatsLoading.value = true
      
      try {
        const res = await getSeats({ study_room: room.id })
        seats.value = res.data
      } catch (error) {
        console.error('加载座位失败:', error)
        ElMessage.error('加载座位失败')
      } finally {
        seatsLoading.value = false
      }
    }
    
    // 计算拥挤度百分比（使用实时数据）
    const getOccupancyRate = (room) => {
      if (!room.total_seats || room.total_seats === 0) return 0
      // 使用实时计算的可用座位数，确保与学生端一致
      const availableSeats = room.real_available_seats !== undefined ? room.real_available_seats : room.available_seats
      const occupiedSeats = room.total_seats - availableSeats
      return Math.round((occupiedSeats / room.total_seats) * 100)
    }
    
    // 获取已占用座位数（使用实时数据）
    const getOccupiedSeats = (room) => {
      // 使用实时计算的可用座位数
      const availableSeats = room.real_available_seats !== undefined ? room.real_available_seats : room.available_seats
      return room.total_seats - availableSeats
    }
    
    // 获取进度条颜色
    const getProgressColor = (room) => {
      const rate = getOccupancyRate(room)
      if (rate < 30) return '#67c23a'  // 绿色
      if (rate < 70) return '#e6a23c'  // 橙色
      return '#f56c6c'  // 红色
    }
    
    // 获取拥挤度文本
    const getOccupancyText = (room) => {
      const rate = getOccupancyRate(room)
      if (rate < 30) return `${rate}% (空闲)`
      if (rate < 70) return `${rate}% (适中)`
      return `${rate}% (拥挤)`
    }
    
    // 获取房间卡片样式
    const getRoomCardClass = (room) => {
      const rate = getOccupancyRate(room)
      if (rate < 30) return 'room-idle'
      if (rate < 70) return 'room-moderate'
      return 'room-crowded'
    }
    
    // 获取拥挤度等级类型
    const getCrowdLevelType = (room) => {
      const rate = getOccupancyRate(room)
      if (rate < 30) return 'success'
      if (rate < 70) return 'warning'
      return 'danger'
    }
    
    // 获取拥挤度文本描述
    const getCrowdLevelText = (room) => {
      const rate = getOccupancyRate(room)
      let level = ''
      if (rate < 30) level = '空闲'
      else if (rate < 70) level = '适中'
      else level = '拥挤'
      return `拥挤度: ${rate}% (${level})`
    }
    
    // 切换座位状态
    const handleToggleSeatStatus = async (seat) => {
      const action = seat.is_active ? '禁用' : '启用'
      const tip = seat.is_active 
        ? `禁用后，学生将无法查看和预约该座位，适用于座位损坏等场景。` 
        : `启用后，学生可以正常预约该座位。`
      
      ElMessageBox.confirm(
        `确定要${action}座位「${seat.seat_number}」吗？\n${tip}`,
        `${action}确认`,
        {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        }
      ).then(async () => {
        try {
          await toggleSeatStatus(seat.id)
          ElMessage.success(`${action}成功`)
          // 重新加载座位列表
          await viewRoomSeats(selectedRoom.value)
        } catch (error) {
          console.error(`${action}失败:`, error)
          ElMessage.error(`${action}失败`)
        }
      }).catch(() => {})
    }
    
    // 生成预约二维码
    const handleGenerateBookingQR = async (seat) => {
      try {
        const res = await getSeatBookingQR(seat.id)
        qrSeatInfo.value = {
          seat_number: res.data.seat_number,
          study_room_name: res.data.study_room_name
        }
        qrData.value = res.data.qr_data
        qrDialogTitle.value = '预约二维码'
        qrDialogVisible.value = true
        
        await nextTick()
        if (qrCodeRef.value) {
          await generateQRCode(res.data.qr_data)
        }
      } catch (error) {
        console.error('获取预约二维码失败:', error)
        ElMessage.error('获取预约二维码失败')
      }
    }
    
    // 生成签到二维码
    const handleGenerateCheckInQR = async (seat) => {
      try {
        const res = await getSeatCheckInQR(seat.id)
        qrSeatInfo.value = {
          seat_number: res.data.seat_number,
          study_room_name: res.data.study_room_name
        }
        qrData.value = res.data.qr_data
        qrDialogTitle.value = '签到二维码'
        qrDialogVisible.value = true
        
        await nextTick()
        if (qrCodeRef.value) {
          await generateQRCode(res.data.qr_data)
        }
      } catch (error) {
        console.error('获取签到二维码失败:', error)
        ElMessage.error('获取签到二维码失败')
      }
    }
    
    // 生成二维码图片
    const generateQRCode = async (text) => {
      try {
        await QRCode.toCanvas(qrCodeRef.value, text, {
          width: 256,
          margin: 2
        })
      } catch (error) {
        console.error('生成二维码失败:', error)
        ElMessage.error('生成二维码失败')
      }
    }
    
    // 复制二维码URL
    const copyQRUrl = () => {
      navigator.clipboard.writeText(qrData.value).then(() => {
        ElMessage.success('已复制到剪贴板')
      }).catch(() => {
        ElMessage.error('复制失败')
      })
    }
    
    // 下载二维码
    const downloadQRCode = () => {
      if (!qrCodeRef.value) return
      
      const canvas = qrCodeRef.value
      const url = canvas.toDataURL('image/png')
      const link = document.createElement('a')
      link.download = `${qrSeatInfo.value.seat_number}_${qrDialogTitle.value}.png`
      link.href = url
      link.click()
    }
    
    // 编辑座位图标
    const handleEditSeatIcons = (seat) => {
      editingSeat.value = {
        id: seat.id,
        seat_number: seat.seat_number,
        study_room_name: seat.study_room_name || selectedRoom.value.name
      }
      seatForm.value = {
        has_power: seat.has_power || false,
        has_lamp: seat.has_lamp || false
      }
      editSeatDialogVisible.value = true
    }
    
    // 更新座位图标
    const handleUpdateSeatIcons = async () => {
      updatingSeat.value = true
      try {
        await updateSeat(editingSeat.value.id, {
          has_power: seatForm.value.has_power,
          has_lamp: seatForm.value.has_lamp
        })
        ElMessage.success('更新成功')
        editSeatDialogVisible.value = false
        // 重新加载座位列表
        await viewRoomSeats(selectedRoom.value)
      } catch (error) {
        console.error('更新座位图标失败:', error)
        const errorMsg = error.response?.data?.message || error.message || '更新失败'
        ElMessage.error(`更新座位图标失败: ${errorMsg}`)
      } finally {
        updatingSeat.value = false
      }
    }
    
    onMounted(() => {
      loadStudyRooms()
    })
    
    return {
      Refresh,
      Cpu,
      Sunny,
      QrCode,
      Check,
      Download,
      loading,
      studyRooms,
      seatsDialogVisible,
      seatsLoading,
      selectedRoom,
      seats,
      qrDialogVisible,
      qrDialogTitle,
      qrData,
      qrSeatInfo,
      qrCodeRef,
      editSeatDialogVisible,
      editingSeat,
      seatForm,
      updatingSeat,
      loadStudyRooms,
      viewRoomSeats,
      getOccupancyRate,
      getOccupiedSeats,
      getProgressColor,
      getOccupancyText,
      getRoomCardClass,
      getCrowdLevelType,
      getCrowdLevelText,
      handleToggleSeatStatus,
      handleGenerateBookingQR,
      handleGenerateCheckInQR,
      copyQRUrl,
      downloadQRCode,
      handleEditSeatIcons,
      handleUpdateSeatIcons
    }
  }
}
</script>

<style scoped>
.page {
  width: 100%;
}

.overview-card {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.room-card {
  margin-bottom: 20px;
  transition: all 0.3s;
  border-left: 4px solid transparent;
}

.room-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 8px 16px rgba(0, 0, 0, 0.15);
}

.room-idle {
  border-left-color: #67c23a;
}

.room-moderate {
  border-left-color: #e6a23c;
}

.room-crowded {
  border-left-color: #f56c6c;
}

.room-header {
  margin-bottom: 15px;
}

.room-name {
  font-size: 18px;
  font-weight: bold;
  color: #303133;
  margin-bottom: 5px;
}

.room-location {
  font-size: 14px;
  color: #909399;
}

.occupancy-info {
  margin-top: 15px;
}

.occupancy-text {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 10px;
  padding: 8px 0;
}

.occupancy-text .label {
  font-size: 14px;
  color: #606266;
}

.occupancy-text .value {
  font-size: 16px;
  font-weight: bold;
}

.seat-stats {
  display: flex;
  justify-content: space-between;
  margin-top: 15px;
  padding-top: 15px;
  border-top: 1px solid #ebeef5;
}

.stat-item {
  text-align: center;
}

.stat-label {
  display: block;
  font-size: 12px;
  color: #909399;
  margin-bottom: 5px;
}

.stat-value {
  display: block;
  font-size: 20px;
  font-weight: bold;
  color: #303133;
}

.dialog-header {
  margin-bottom: 20px;
  text-align: center;
}

.seats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(100px, 1fr));
  gap: 15px;
  max-height: 60vh;
  overflow-y: auto;
}

.seat-item {
  padding: 12px;
  border: 2px solid #dcdfe6;
  border-radius: 8px;
  text-align: center;
  transition: all 0.3s;
}

.seat-available {
  background: #f0f9ff;
  border-color: #67c23a;
}

.seat-occupied {
  background: #fef0f0;
  border-color: #f56c6c;
}

.seat-temp-leave {
  background: #fdf6ec;
  border-color: #e6a23c;
}

.seat-disabled {
  background: #f5f7fa;
  border-color: #909399;
  color: #909399;
}

.seat-disabled .seat-number {
  color: #909399;
}

.seat-disabled .seat-info {
  color: #c0c4cc;
}

.seat-number {
  font-size: 16px;
  font-weight: bold;
  margin-bottom: 8px;
}

.seat-info {
  display: flex;
  justify-content: center;
  gap: 8px;
  margin-bottom: 8px;
  font-size: 14px;
  min-height: 22px;
  align-items: center;
}

.seat-status {
  font-size: 12px;
  color: #909399;
}

.seat-actions {
  display: flex;
  gap: 3px;
  margin-top: 6px;
  justify-content: center;
  align-items: center;
}

.action-btn {
  width: 24px;
  height: 24px;
  padding: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  font-size: 10px;
  min-width: 24px;
  flex-shrink: 0;
}

.action-btn:not(.is-circle) {
  border-radius: 12px;
  padding: 0 6px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  max-width: 36px;
}

.action-btn .el-icon {
  font-size: 12px;
}

.seat-legend-admin {
  display: flex;
  align-items: center;
  gap: 20px;
  margin-top: 20px;
  padding-top: 20px;
  border-top: 1px solid #ebeef5;
  font-size: 14px;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 6px;
  color: #606266;
}

.legend-tip {
  margin-left: auto;
  color: #909399;
  font-size: 12px;
}

.qr-dialog-content {
  text-align: center;
}

.qr-info {
  margin-bottom: 16px;
  text-align: left;
}

.qr-info p {
  margin: 8px 0;
  font-size: 14px;
}

.qr-code-wrapper {
  display: flex;
  justify-content: center;
  margin: 16px 0;
}

.qr-code {
  border: 1px solid #dcdfe6;
  border-radius: 4px;
}
</style>
