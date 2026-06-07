<template>
  <div class="seats-page">
    <el-card class="filter-card" shadow="hover">
      <div class="filter-row">
        <el-select v-model="filters.building" placeholder="选择楼栋" clearable @change="handleBuildingChange" style="width: 150px">
          <el-option
            v-for="building in buildings"
            :key="building"
            :label="building"
            :value="building"
          />
        </el-select>
        
        <el-select v-model="filters.floor" placeholder="选择楼层" clearable @change="handleFloorChange" style="width: 150px">
          <el-option
            v-for="floor in floors"
            :key="floor"
            :label="`${floor}楼`"
            :value="floor"
          />
        </el-select>
        
        <el-select v-model="filters.study_room" placeholder="选择自习室" clearable @change="loadSeats" style="width: 200px">
          <el-option
            v-for="room in studyRooms"
            :key="room.id"
            :label="room.name"
            :value="room.id"
          />
        </el-select>
        
        <el-button type="primary" @click="loadSeats" :icon="Search">查询座位</el-button>
        <el-button @click="showOverview" :icon="Grid">查看概览</el-button>
      </div>
    </el-card>
    
    <!-- 自习室拥挤度概览 -->
    <el-card v-if="showOverviewMode" class="overview-card" shadow="hover">
      <template #header>
        <div class="card-header">
          <span>自习室拥挤度概览</span>
          <el-tag>实时数据</el-tag>
        </div>
      </template>
      
      <el-row :gutter="20" v-loading="overviewLoading">
        <el-col :span="6" v-for="room in allStudyRooms" :key="room.id">
          <el-card shadow="hover" class="room-card" :class="getRoomCardClass(room)">
            <div class="room-header">
              <div class="room-name">{{ room.name }}</div>
              <div class="room-location">{{ room.building }} - {{ room.floor }}楼</div>
            </div>
            
            <div class="occupancy-info">
              <el-progress 
                :percentage="getRoomOccupancyRate(room)" 
                :color="getRoomProgressColor(room)"
                :stroke-width="8"
              />
              <div class="occupancy-text">
                <span class="label">拥挤度:</span>
                <span class="value" :style="{ color: getRoomProgressColor(room) }">
                  {{ getRoomOccupancyText(room) }}
                </span>
              </div>
              <div class="seat-stats">
                <div class="stat-item">
                  <span class="stat-label">总座位:</span>
                  <span class="stat-value">{{ room.real_total_seats !== undefined ? room.real_total_seats : room.total_seats }}</span>
                </div>
                <div class="stat-item">
                  <span class="stat-label">已占用:</span>
                  <span class="stat-value">{{ getRoomOccupiedSeats(room) }}</span>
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
              @click="selectRoom(room)" 
              style="width: 100%; margin-top: 12px;"
              size="small"
            >
              查看座位详情
            </el-button>
          </el-card>
        </el-col>
      </el-row>
      
      <el-empty v-if="!overviewLoading && allStudyRooms.length === 0" description="暂无自习室数据" />
    </el-card>

    <!-- 清理占座提示 -->
    <el-alert
      v-if="selectedRoomInfo && seats.length > 0"
      title="提示：已占用的座位可通过右键点击申请清理占座物品"
      type="info"
      :closable="false"
      show-icon
      class="cleanup-hint-alert"
    />
    
    <!-- 自习室信息卡片 -->
    <div v-if="selectedRoomInfo && seats.length > 0" class="room-info-card">
      <div class="room-info-content">
        <div class="room-details-section">
          <div class="room-left-section">
            <!-- 上部区域：图片左侧，标题右侧 -->
            <div class="room-top-section">
              <!-- 左侧：自习室图片 -->
              <div class="room-image-wrapper">
                <img 
                  v-if="selectedRoomInfo && selectedRoomInfo.image" 
                  :src="getImageUrl(selectedRoomInfo.image)" 
                  :alt="selectedRoomInfo.name"
                  class="room-image"
                  @error="handleImageError"
                />
                <div v-else class="image-placeholder">
                  <el-icon :size="48"><Picture /></el-icon>
                  <p>暂无图片</p>
                </div>
              </div>
              
              <!-- 右侧：标题和标签 -->
              <div class="room-title-area">
                <div class="title-wrapper">
                  <h2 class="room-title">{{ selectedRoomInfo.name }}</h2>
                </div>
                <div class="meta-wrapper">
                  <div class="meta-item">
                    <el-icon class="meta-icon"><Location /></el-icon>
                    <span class="meta-text">{{ selectedRoomInfo.building }} - {{ selectedRoomInfo.floor }}楼</span>
                  </div>
                  <div class="meta-divider"></div>
                  <div class="meta-item">
                    <el-icon class="meta-icon" :class="getAvailabilityType()"><Cpu /></el-icon>
                    <span class="meta-text" :class="getAvailabilityType()">{{ getAvailabilityText() }}</span>
                  </div>
                </div>
              </div>
            </div>
            
            <!-- 下部区域：介绍和统计 -->
            <div class="room-description">
              <h3 class="desc-title">
                <el-icon><InfoFilled /></el-icon>
                自习室介绍
              </h3>
              <p class="desc-content">{{ selectedRoomInfo.description || '暂无介绍' }}</p>
            </div>
            
            <div class="room-stats">
              <div class="stat-item">
                <div class="stat-icon">
                  <el-icon><Grid /></el-icon>
                </div>
                <div class="stat-content">
                  <span class="stat-label">总座位</span>
                  <span class="stat-value">{{ getTotalSeats() }}</span>
                </div>
              </div>
              <div class="stat-item">
                <div class="stat-icon success">
                  <el-icon><CircleCheck /></el-icon>
                </div>
                <div class="stat-content">
                  <span class="stat-label">可用座位</span>
                  <span class="stat-value success">{{ getAvailableSeats() }}</span>
                </div>
              </div>
              <div class="stat-item">
                <div class="stat-icon warning">
                  <el-icon><Warning /></el-icon>
                </div>
                <div class="stat-content">
                  <span class="stat-label">使用率</span>
                  <span class="stat-value warning">{{ getUsageRate() }}%</span>
                </div>
              </div>
            </div>
          </div>
          
          <div class="room-right-section">
            <div class="promo-card">
              <div class="promo-header">
                <el-icon class="promo-icon" :size="24"><Star /></el-icon>
                <h3 class="promo-title">使用提示</h3>
              </div>
              <ul class="promo-list">
                <li class="promo-item">
                  <el-icon class="item-icon"><Check /></el-icon>
                  <span>请遵守安静原则，保持自习室秩序</span>
                </li>
                <li class="promo-item">
                  <el-icon class="item-icon"><Check /></el-icon>
                  <span>预约后请及时签到，避免违规记录</span>
                </li>
                <li class="promo-item">
                  <el-icon class="item-icon"><Check /></el-icon>
                  <span>临时离开请使用临时离开功能</span>
                </li>
                <li class="promo-item">
                  <el-icon class="item-icon"><Check /></el-icon>
                  <span>爱护设施，保持清洁卫生</span>
                </li>
                <li class="promo-item">
                  <el-icon class="item-icon"><Check /></el-icon>
                  <span>离开时请及时签退并带走私人物品</span>
                </li>
              </ul>
            </div>
            
            <div class="tips-card">
              <div class="tips-icon">
                <el-icon :size="24"><WarnTriangleFilled /></el-icon>
              </div>
              <div class="tips-content">
                <h4 class="tips-title">注意事项</h4>
                <p class="tips-text">单次预约时长不能超过<strong>2小时</strong>，请合理安排学习时间。</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <el-card class="seats-card" shadow="hover" v-loading="loading" v-if="filters.study_room">
      <template #header>
        <div class="card-header">
          <span>座位列表</span>
          <div class="header-right">
            <el-tag v-if="seats.length > 0">共 {{ getTotalSeats() }} 个座位</el-tag>
            <el-tag v-if="seats.length > 0" :type="getCrowdLevelType()">{{ getCrowdLevelText() }}</el-tag>
          </div>
        </div>
      </template>
      
      <div class="seats-layout" v-if="seats.length > 0">
        <!-- 座位布局区域 -->
        <div class="seats-container">
          <!-- 左侧分区 -->
          <div class="seat-section left-section">
            <div class="section-label">左侧区域</div>
            <div class="seats-row" v-for="(row, index) in getLeftSeats()" :key="'left-' + index">
              <div
                v-for="seat in row"
                :key="seat.id"
                class="seat-item"
                :class="{
                  'seat-available': seat.is_active && seat.status === 'available', 
                  'seat-occupied': seat.is_active && seat.status === 'occupied',
                  'seat-temp-leave': seat.is_active && seat.status === 'temp_leave',
                  'seat-disabled': !seat.is_active
                }"
                @click="seat.is_active && seat.status === 'available' ? handleSeatClick(seat) : null"
                @contextmenu.prevent="seat.is_active && seat.status === 'occupied' ? handleSeatRightClick($event, seat) : null"
              >
                <div class="seat-number">{{ seat.seat_number }}</div>
                <div class="seat-info">
                  <el-icon v-if="seat.has_power"><Cpu /></el-icon>
                  <el-icon v-if="seat.has_lamp"><Sunny /></el-icon>
                </div>
                <div class="seat-status">
                  {{ !seat.is_active ? '不可用' : (seat.status === 'available' ? '空闲' : (seat.status === 'temp_leave' ? '临时离开' : '已占用')) }}
                </div>
              </div>
            </div>
          </div>
          
          <!-- 中间过道 -->
          <div class="aisle center-aisle">
            <div class="aisle-label">
              <el-icon><Right /></el-icon>
              <span>主过道</span>
              <el-icon><Right /></el-icon>
            </div>
          </div>
          
          <!-- 右侧分区 -->
          <div class="seat-section right-section">
            <div class="section-label">右侧区域</div>
            <div class="seats-row" v-for="(row, index) in getRightSeats()" :key="'right-' + index">
              <div
                v-for="seat in row"
                :key="seat.id"
                class="seat-item"
                :class="{
                  'seat-available': seat.is_active && seat.status === 'available', 
                  'seat-occupied': seat.is_active && seat.status === 'occupied',
                  'seat-temp-leave': seat.is_active && seat.status === 'temp_leave',
                  'seat-disabled': !seat.is_active
                }"
                @click="seat.is_active && seat.status === 'available' ? handleSeatClick(seat) : null"
                @contextmenu.prevent="seat.is_active && seat.status === 'occupied' ? handleSeatRightClick($event, seat) : null"
              >
                <div class="seat-number">{{ seat.seat_number }}</div>
                <div class="seat-info">
                  <el-icon v-if="seat.has_power"><Cpu /></el-icon>
                  <el-icon v-if="seat.has_lamp"><Sunny /></el-icon>
                </div>
                <div class="seat-status">
                  {{ !seat.is_active ? '不可用' : (seat.status === 'available' ? '空闲' : (seat.status === 'temp_leave' ? '临时离开' : '已占用')) }}
                </div>
              </div>
            </div>
          </div>
        </div>
        
        <!-- 图例说明 -->
        <div class="seat-legend">
          <div class="legend-item">
            <div class="legend-color available"></div>
            <span>空闲</span>
          </div>
          <div class="legend-item">
            <div class="legend-color occupied"></div>
            <span>已占用</span>
          </div>
          <div class="legend-item">
            <div class="legend-color temp-leave"></div>
            <span>临时离开</span>
          </div>
          <div class="legend-item">
            <div class="legend-color disabled"></div>
            <span>不可用</span>
          </div>
          <div class="legend-item">
            <el-icon><Cpu /></el-icon>
            <span>有电源</span>
          </div>
          <div class="legend-item">
            <el-icon><Sunny /></el-icon>
            <span>有台灯</span>
          </div>
        </div>
      </div>
      
      <el-empty v-else description="暂无座位数据" />
    </el-card>

    <!-- 预约对话框 -->
    <el-dialog v-model="bookingDialogVisible" title="预约座位" width="500px">
      <el-form :model="bookingForm" :rules="bookingRules" ref="bookingFormRef" label-width="100px">
        <el-form-item label="座位号">
          <el-input v-model="selectedSeat.seat_number" disabled />
        </el-form-item>
        
        <el-form-item label="预约日期" prop="booking_date">
          <el-date-picker
            v-model="bookingForm.booking_date"
            type="date"
            placeholder="选择日期"
            :disabled-date="disabledDate"
            style="width: 100%"
          />
        </el-form-item>
        
        <el-form-item label="开始时间" prop="start_time">
          <el-time-picker
            v-model="bookingForm.start_time"
            format="HH:mm"
            placeholder="选择开始时间"
            style="width: 100%"
          />
        </el-form-item>
        
        <el-form-item label="结束时间" prop="end_time">
          <el-time-picker
            v-model="bookingForm.end_time"
            format="HH:mm"
            placeholder="选择结束时间"
            style="width: 100%"
          />
        </el-form-item>
        
        <el-alert
          title="提示：单次预约时长不能超过2小时"
          type="info"
          :closable="false"
          style="margin-bottom: 20px"
        />
      </el-form>
      
      <template #footer>
        <el-button @click="bookingDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleBooking" :loading="bookingLoading">确定预约</el-button>
      </template>
    </el-dialog>
    
    <!-- 清理申请对话框 -->
    <el-dialog v-model="cleanupDialogVisible" title="申请清理占座物品" width="500px">
      <el-form :model="cleanupForm" :rules="cleanupRules" ref="cleanupFormRef" label-width="100px">
        <el-form-item label="座位号">
          <el-input v-model="selectedSeat.seat_number" disabled />
        </el-form-item>
        
        <el-form-item label="自习室">
          <el-input :value="selectedSeat.study_room_name" disabled />
        </el-form-item>
        
        <el-form-item label="申请原因" prop="reason">
          <el-input
            v-model="cleanupForm.reason"
            type="textarea"
            :rows="4"
            placeholder="请说明申请清理的原因（可选）"
          />
        </el-form-item>
        
        <el-alert
          title="提示：申请后请等待管理员处理，处理结果将通过通知告知您"
          type="info"
          :closable="false"
          style="margin-bottom: 20px"
        />
      </el-form>
      
      <template #footer>
        <el-button @click="cleanupDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleCleanupRequest" :loading="cleanupLoading">提交申请</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { 
  Search, 
  Grid, 
  Location,
  Picture,
  InfoFilled,
  Cpu,
  CircleCheck,
  Warning,
  Star,
  Check,
  WarnTriangleFilled,
  Sunny,
  Right
} from '@element-plus/icons-vue'
import { getBuildings, getFloors, getStudyRooms, getSeats, createBooking, createCleanupRequest } from '@/api'

export default {
  name: 'StudentSeats',
  components: {
    Search,
    Grid,
    Location,
    Picture,
    InfoFilled,
    Cpu,
    CircleCheck,
    Warning,
    Star,
    Check,
    WarnTriangleFilled,
    Sunny,
    Right
  },
  setup() {
    const loading = ref(false)
    const buildings = ref([])
    const floors = ref([])
    const studyRooms = ref([])
    const seats = ref([])
    const selectedRoomInfo = ref(null)  // 当前选中的自习室信息
    
    // 概览模式相关
    const showOverviewMode = ref(true)  // 默认显示概览
    const overviewLoading = ref(false)
    const allStudyRooms = ref([])
    
    const filters = ref({
      building: '',
      floor: '',
      study_room: ''
    })
    
    const bookingDialogVisible = ref(false)
    const bookingLoading = ref(false)
    const selectedSeat = ref({})
    const bookingFormRef = ref(null)
    
    const bookingForm = ref({
      booking_date: '',
      start_time: '',
      end_time: ''
    })
    
    const bookingRules = {
      booking_date: [{ required: true, message: '请选择预约日期', trigger: 'change' }],
      start_time: [{ required: true, message: '请选择开始时间', trigger: 'change' }],
      end_time: [{ required: true, message: '请选择结束时间', trigger: 'change' }]
    }
    
    // 清理申请相关
    const cleanupDialogVisible = ref(false)
    const cleanupLoading = ref(false)
    const cleanupFormRef = ref(null)
    const cleanupForm = ref({
      reason: ''
    })
    
    const cleanupRules = {
      reason: [{ max: 500, message: '原因不能超过500字', trigger: 'blur' }]
    }
    
    // 加载所有自习室概览
    const loadAllStudyRooms = async () => {
      overviewLoading.value = true
      try {
        const res = await getStudyRooms()
        allStudyRooms.value = res.data
      } catch (error) {
        console.error('加载自习室概览失败:', error)
        ElMessage.error('加载自习室概览失败')
      } finally {
        overviewLoading.value = false
      }
    }
    
    // 显示概览模式
    const showOverview = () => {
      // 清空筛选条件
      filters.value.building = ''
      filters.value.floor = ''
      filters.value.study_room = ''
      floors.value = []
      studyRooms.value = []
      seats.value = []
      selectedRoomInfo.value = null
      
      // 显示概览模式并加载数据
      showOverviewMode.value = true
      loadAllStudyRooms()
    }
    
    // 选择自习室（从概览进入座位详情）
    const selectRoom = async (room) => {
      // 设置筛选条件
      filters.value.building = room.building
      filters.value.floor = room.floor
      filters.value.study_room = room.id
      
      // 保存选中的自习室信息
      selectedRoomInfo.value = room
      
      // 先关闭概览模式
      showOverviewMode.value = false
      
      try {
        // 加载楼层选项
        const floorsRes = await getFloors(room.building)
        floors.value = [...new Set(floorsRes.data)].sort((a, b) => a - b)
        
        // 加载自习室选项
        const roomsRes = await getStudyRooms({
          building: room.building,
          floor: room.floor
        })
        studyRooms.value = roomsRes.data
        
        // 加载座位数据
        await loadSeats()
        
        // 平滑滚动到座位列表区域
        setTimeout(() => {
          const seatsCard = document.querySelector('.seats-card')
          if (seatsCard) {
            seatsCard.scrollIntoView({ 
              behavior: 'smooth', 
              block: 'start' 
            })
          }
        }, 300)
        
      } catch (error) {
        console.error('加载自习室详情失败:', error)
        ElMessage.error('加载失败，请重试')
      }
    }
    
    // 加载楼栋列表
    const loadBuildings = async () => {
      try {
        const res = await getBuildings()
        // 确保去重
        buildings.value = [...new Set(res.data)]
      } catch (error) {
        console.error('加载楼栋失败:', error)
      }
    }
    
    // 楼栋变化
    const handleBuildingChange = async () => {
      filters.value.floor = ''
      filters.value.study_room = ''
      floors.value = []
      studyRooms.value = []
      seats.value = []
      
      if (filters.value.building) {
        try {
          const res = await getFloors(filters.value.building)
          // 确保去重并排序
          floors.value = [...new Set(res.data)].sort((a, b) => a - b)
        } catch (error) {
          console.error('加载楼层失败:', error)
        }
      }
      
      return Promise.resolve()
    }
    
    // 楼层变化
    const handleFloorChange = async () => {
      filters.value.study_room = ''
      studyRooms.value = []
      seats.value = []
      
      if (filters.value.building && filters.value.floor) {
        try {
          const res = await getStudyRooms({
            building: filters.value.building,
            floor: filters.value.floor
          })
          studyRooms.value = res.data
        } catch (error) {
          console.error('加载自习室失败:', error)
        }
      }
      
      return Promise.resolve()
    }
    
    // 加载座位
    const loadSeats = async () => {
      if (!filters.value.study_room) {
        ElMessage.warning('请先选择自习室')
        return
      }
      
      // 切换到座位详情模式
      showOverviewMode.value = false
      
      loading.value = true
      try {
        const res = await getSeats({ study_room: filters.value.study_room })
        seats.value = res.data
        
        // 获取当前选中的自习室信息
        const selectedRoom = studyRooms.value.find(room => room.id === filters.value.study_room)
        if (selectedRoom) {
          selectedRoomInfo.value = selectedRoom
        }
      } catch (error) {
        console.error('加载座位失败:', error)
      } finally {
        loading.value = false
      }
    }
    
    // 点击座位
    const handleSeatClick = (seat) => {
      if (seat.status === 'occupied') {
        ElMessageBox.confirm(
          '该座位已被占用，您可以申请清理占座物品。', 
          '提示', 
          {
            confirmButtonText: '申请清理',
            cancelButtonText: '取消',
            type: 'warning'
          }
        ).then(() => {
          openCleanupDialog(seat)
        }).catch(() => {})
        return
      }
      
      if (seat.status === 'temp_leave') {
        ElMessage.warning('该座位临时离开中，请选择其他座位')
        return
      }
      
      selectedSeat.value = seat
      bookingForm.value = {
        booking_date: new Date(),
        start_time: '',
        end_time: ''
      }
      bookingDialogVisible.value = true
    }
    
    // 右键点击座位
    const handleSeatRightClick = (event, seat) => {
      if (seat.status === 'occupied' || seat.status === 'temp_leave') {
        ElMessageBox.confirm(
          '该座位已被占用，您可以申请清理占座物品。', 
          '提示', 
          {
            confirmButtonText: '申请清理',
            cancelButtonText: '取消',
            type: 'warning'
          }
        ).then(() => {
          openCleanupDialog(seat)
        }).catch(() => {})
      }
    }
    
    // 打开清理申请对话框
    const openCleanupDialog = (seat) => {
      selectedSeat.value = seat
      cleanupForm.value = {
        reason: ''
      }
      cleanupDialogVisible.value = true
    }
    
    // 禁用过去的日期
    const disabledDate = (time) => {
      return time.getTime() < Date.now() - 8.64e7
    }
    
    // 提交预约
    const handleBooking = async () => {
      if (!bookingFormRef.value) return
      
      await bookingFormRef.value.validate(async (valid) => {
        if (valid) {
          bookingLoading.value = true
          
          try {
            const data = {
              seat: selectedSeat.value.id,
              booking_date: formatDate(bookingForm.value.booking_date),
              start_time: formatTime(bookingForm.value.start_time),
              end_time: formatTime(bookingForm.value.end_time)
            }
            
            await createBooking(data)
            ElMessage.success('预约成功')
            bookingDialogVisible.value = false
            loadSeats()
          } catch (error) {
            console.error('预约失败:', error)
          } finally {
            bookingLoading.value = false
          }
        }
      })
    }
    
    // 格式化日期
    const formatDate = (date) => {
      const d = new Date(date)
      const year = d.getFullYear()
      const month = String(d.getMonth() + 1).padStart(2, '0')
      const day = String(d.getDate()).padStart(2, '0')
      return `${year}-${month}-${day}`
    }
    
    // 格式化时间
    const formatTime = (time) => {
      const d = new Date(time)
      const hours = String(d.getHours()).padStart(2, '0')
      const minutes = String(d.getMinutes()).padStart(2, '0')
      return `${hours}:${minutes}:00`
    }
    
    // 提交清理申请
    const handleCleanupRequest = async () => {
      if (!cleanupFormRef.value) return
      
      await cleanupFormRef.value.validate(async (valid) => {
        if (valid) {
          cleanupLoading.value = true
          
          try {
            const data = {
              seat: selectedSeat.value.id,
              reason: cleanupForm.value.reason
            }
            
            await createCleanupRequest(data)
            ElMessage.success('申请已提交，请等待管理员处理')
            cleanupDialogVisible.value = false
          } catch (error) {
            console.error('申请失败:', error)
          } finally {
            cleanupLoading.value = false
          }
        }
      })
    }
    
    // 计算拥挤度百分比
    const getOccupancyRate = () => {
      if (seats.value.length === 0) return 0
      const occupiedCount = seats.value.filter(seat => 
        seat.status === 'occupied' || seat.status === 'temp_leave'
      ).length
      return Math.round((occupiedCount / seats.value.length) * 100)
    }
    
    // 获取拥挤度等级类型（用于标签颜色）
    const getCrowdLevelType = () => {
      const rate = getOccupancyRate()
      if (rate < 30) return 'success'  // 绿色 - 空闲
      if (rate < 70) return 'warning'  // 橙色 - 适中
      return 'danger'  // 红色 - 拥挤
    }
    
    // 获取拥挤度文本描述
    const getCrowdLevelText = () => {
      const rate = getOccupancyRate()
      let level = ''
      if (rate < 30) level = '空闲'
      else if (rate < 70) level = '适中'
      else level = '拥挤'
      return `拥挤度: ${rate}% (${level})`
    }
    
    // ========== 概览模式的拥挤度计算函数 ==========
    
    // 计算自习室拥挤度百分比
    const getRoomOccupancyRate = (room) => {
      if (!room.total_seats || room.total_seats === 0) return 0
      const availableSeats = room.real_available_seats !== undefined ? room.real_available_seats : room.available_seats
      const occupiedSeats = room.total_seats - availableSeats
      return Math.round((occupiedSeats / room.total_seats) * 100)
    }
    
    // 获取已占用座位数
    const getRoomOccupiedSeats = (room) => {
      const availableSeats = room.real_available_seats !== undefined ? room.real_available_seats : room.available_seats
      return room.total_seats - availableSeats
    }
    
    // 获取进度条颜色
    const getRoomProgressColor = (room) => {
      const rate = getRoomOccupancyRate(room)
      if (rate < 30) return '#67c23a'
      if (rate < 70) return '#e6a23c'
      return '#f56c6c'
    }
    
    // 获取拥挤度文本
    const getRoomOccupancyText = (room) => {
      const rate = getRoomOccupancyRate(room)
      if (rate < 30) return `${rate}% (空闲)`
      if (rate < 70) return `${rate}% (适中)`
      return `${rate}% (拥挤)`
    }
    
    // 获取房间卡片样式
    const getRoomCardClass = (room) => {
      const rate = getRoomOccupancyRate(room)
      if (rate < 30) return 'room-idle'
      if (rate < 70) return 'room-moderate'
      return 'room-crowded'
    }
    
    onMounted(() => {
      loadBuildings()
      loadAllStudyRooms()  // 默认加载概览
    })
    
    // 自习室信息卡片相关方法
    // 获取总座位数（基于实际加载的座位数据，包括启用和禁用的座位）
    const getTotalSeats = () => {
      return seats.value.length
    }
    
    // 获取可用座位总数（仅统计启用状态的座位，用于使用率计算）
    const getActiveSeats = () => {
      return seats.value.filter(seat => seat.is_active).length
    }
    
    // 获取空闲座位数（基于实际加载的座位数据，仅统计启用且空闲的座位）
    const getAvailableSeats = () => {
      return seats.value.filter(seat => seat.is_active && seat.status === 'available').length
    }
    
    // 获取可用性类型（基于可用座位数据，使用已占用座位比例计算）
    const getAvailabilityType = () => {
      const activeTotal = getActiveSeats()
      const available = getAvailableSeats()
      if (activeTotal === 0) return 'info'
      const occupied = activeTotal - available
      const rate = (occupied / activeTotal) * 100
      
      if (rate < 30) return 'success'
      if (rate < 70) return 'warning'
      return 'danger'
    }
    
    // 获取可用性文本（基于可用座位数据，使用已占用座位比例计算）
    const getAvailabilityText = () => {
      const activeTotal = getActiveSeats()
      const available = getAvailableSeats()
      if (activeTotal === 0) return '未知'
      const occupied = activeTotal - available
      const rate = Math.round((occupied / activeTotal) * 100)
      
      if (rate < 30) return '座位充足'
      if (rate < 70) return '座位适中'
      return '座位紧张'
    }
    
    // 获取使用率（已占用座位占可用座位的比例，不可用座位不计入统计基数）
    const getUsageRate = () => {
      const activeTotal = getActiveSeats()
      const available = getAvailableSeats()
      if (activeTotal === 0) return 0
      const occupied = activeTotal - available
      return Math.round((occupied / activeTotal) * 100)
    }
    
    // 获取图片URL（处理相对路径和绝对路径）
    const getImageUrl = (imageUrl) => {
      if (!imageUrl) return null
      
      // 如果已经是完整URL（http://或https://），直接返回
      if (imageUrl.startsWith('http://') || imageUrl.startsWith('https://')) {
        return imageUrl
      }
      
      // 如果是相对路径，确保以/开头，这样可以通过代理访问
      if (imageUrl.startsWith('/')) {
        return imageUrl
      }
      
      // 如果既不是完整URL也不是以/开头，添加/
      return '/' + imageUrl
    }
    
    // 图片加载失败处理
    const handleImageError = (e) => {
      console.error('图片加载失败:', e.target.src)
      e.target.style.display = 'none'
      e.target.parentElement.innerHTML = `
        <div class="image-placeholder">
          <i class="el-icon" style="font-size: 64px; color: #909399;"><svg>...</svg></i>
          <p>图片加载失败</p>
        </div>
      `
    }
    
    // 座位分组函数 - 将座位分为左右两区，每区4列
    const getLeftSeats = () => {
      const leftSeats = seats.value.filter((seat, index) => index % 8 < 4)
      return chunkArray(leftSeats, 4) // 每行4个座位
    }
    
    const getRightSeats = () => {
      const rightSeats = seats.value.filter((seat, index) => index % 8 >= 4)
      return chunkArray(rightSeats, 4) // 每行4个座位
    }
    
    // 将数组分块，每块指定大小
    const chunkArray = (array, size) => {
      const chunks = []
      for (let i = 0; i < array.length; i += size) {
        chunks.push(array.slice(i, i + size))
      }
      return chunks
    }
    
    return {
      Search,
      Grid,
      loading,
      buildings,
      floors,
      studyRooms,
      seats,
      selectedRoomInfo,
      filters,
      showOverviewMode,
      overviewLoading,
      allStudyRooms,
      bookingDialogVisible,
      bookingLoading,
      selectedSeat,
      bookingForm,
      bookingRules,
      bookingFormRef,
      cleanupDialogVisible,
      cleanupLoading,
      cleanupForm,
      cleanupRules,
      cleanupFormRef,
      handleBuildingChange,
      handleFloorChange,
      loadSeats,
      handleSeatClick,
      handleSeatRightClick,
      disabledDate,
      handleBooking,
      handleCleanupRequest,
      getCrowdLevelType,
      getCrowdLevelText,
      showOverview,
      selectRoom,
      getRoomOccupancyRate,
      getRoomOccupiedSeats,
      getRoomProgressColor,
      getRoomOccupancyText,
      getRoomCardClass,
      getTotalSeats,
      getAvailableSeats,
      getAvailabilityType,
      getAvailabilityText,
      getUsageRate,
      getImageUrl,
      handleImageError,
      getLeftSeats,
      getRightSeats
    }
  }
}
</script>

<style scoped>
.seats-page {
  width: 100%;
}

.filter-card {
  margin-bottom: 20px;
}

.filter-row {
  display: flex;
  gap: 15px;
  align-items: center;
}

.seats-card {
  min-height: 400px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-right {
  display: flex;
  gap: 10px;
  align-items: center;
}

/* 座位布局样式 */
.seats-layout {
  padding: 16px;
}

.seats-container {
  display: flex;
  gap: 30px;
  justify-content: center;
  align-items: flex-start;
  margin-bottom: 20px;
}

/* 分区样式 */
.seat-section {
  flex: 1;
  max-width: 400px;
}

.section-label {
  text-align: center;
  font-size: 12px;
  font-weight: 600;
  color: #667eea;
  padding: 6px 12px;
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.1), rgba(118, 75, 162, 0.1));
  border-radius: 6px;
  margin-bottom: 12px;
}

/* 座位行样式 */
.seats-row {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 8px;
  margin-bottom: 8px;
}

/* 过道样式 */
.aisle {
  display: flex;
  align-items: center;
  justify-content: center;
  min-width: 60px;
  background: linear-gradient(180deg, 
    rgba(102, 126, 234, 0.05) 0%, 
    rgba(118, 75, 162, 0.05) 100%);
  border-left: 2px dashed rgba(102, 126, 234, 0.3);
  border-right: 2px dashed rgba(102, 126, 234, 0.3);
  position: relative;
}

.aisle-label {
  writing-mode: vertical-rl;
  text-orientation: mixed;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 6px;
  font-size: 11px;
  font-weight: 600;
  color: #667eea;
  padding: 16px 0;
}

.aisle-label .el-icon {
  transform: rotate(90deg);
  font-size: 14px;
}

/* 图例样式 */
.seat-legend {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 18px;
  padding: 12px;
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.03), rgba(118, 75, 162, 0.03));
  border-radius: 10px;
  border: 1px solid rgba(102, 126, 234, 0.1);
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  color: #606266;
}

.legend-color {
  width: 16px;
  height: 16px;
  border-radius: 3px;
  border: 2px solid #dcdfe6;
}

.legend-color.available {
  background: #f0f9ff;
  border-color: #67c23a;
}

.legend-color.occupied {
  background: #fef0f0;
  border-color: #f56c6c;
}

.legend-color.temp-leave {
  background: #fdf6ec;
  border-color: #e6a23c;
}

.legend-color.disabled {
  background: #303133;
  border-color: #303133;
}

.legend-item .el-icon {
  font-size: 16px;
  color: #667eea;
}

.seat-item {
  padding: 10px;
  border: 2px solid #dcdfe6;
  border-radius: 6px;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s;
}

.seat-item:hover {
  transform: translateY(-2px);
  box-shadow: 0 3px 10px rgba(0, 0, 0, 0.1);
}

.seat-available {
  background: #f0f9ff;
  border-color: #67c23a;
}

.seat-available:hover {
  background: #67c23a;
  color: white;
}

.seat-occupied {
  background: #fef0f0;
  border-color: #f56c6c;
  cursor: not-allowed;
}

.seat-temp-leave {
  background: #fdf6ec;
  border-color: #e6a23c;
  cursor: not-allowed;
}

.seat-disabled {
  background: #303133;
  border-color: #303133;
  color: #ffffff;
  cursor: not-allowed;
}

.seat-disabled .seat-number {
  color: #ffffff;
}

.seat-disabled .seat-info {
  color: #909399;
}

.seat-disabled .seat-status {
  color: #c0c4cc;
}

.seat-number {
  font-size: 14px;
  font-weight: bold;
  margin-bottom: 4px;
}

.seat-info {
  display: flex;
  justify-content: center;
  gap: 4px;
  margin-bottom: 4px;
  font-size: 12px;
}

.seat-status {
  font-size: 10px;
  color: #909399;
}

/* 概览模式样式 */
.overview-card {
  margin-bottom: 20px;
}

.room-card {
  margin-bottom: 14px;
  transition: all 0.3s;
  border-left: 3px solid transparent;
}

.room-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 6px 12px rgba(0, 0, 0, 0.12);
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
  margin-bottom: 12px;
}

.room-name {
  font-size: 15px;
  font-weight: bold;
  color: #303133;
  margin-bottom: 4px;
}

.room-location {
  font-size: 12px;
  color: #909399;
}

.occupancy-info {
  margin-top: 12px;
}

.occupancy-text {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 8px;
  padding: 6px 0;
}

.occupancy-text .label {
  font-size: 12px;
  color: #606266;
}

.occupancy-text .value {
  font-size: 14px;
  font-weight: bold;
}

.seat-stats {
  display: flex;
  justify-content: space-between;
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px solid #ebeef5;
}

.stat-item {
  text-align: center;
}

.stat-label {
  display: block;
  font-size: 11px;
  color: #909399;
  margin-bottom: 4px;
}

.stat-value {
  display: block;
  font-size: 16px;
  font-weight: bold;
  color: #303133;
}

/* 自习室信息卡片样式 */
.room-info-card {
  margin: 16px 0;
  background: white;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
  transition: all 0.3s ease;
}

.room-info-card:hover {
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
  transform: translateY(-2px);
}

.room-info-content {
  display: block;
}

/* 详情区域 */
.room-details-section {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
  padding: 16px;
}

/* 左侧区域 */
.room-left-section {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

/* 上部区域：图片和标题 */
.room-top-section {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
  align-items: stretch;
  min-height: 180px;
}

/* 图片区域 */
.room-image-wrapper {
  width: 100%;
  height: 180px;
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
  background: linear-gradient(135deg, #f5f7fa 0%, #e9ecef 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.room-image {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.3s ease;
  display: block;
}

.room-image:hover {
  transform: scale(1.05);
}

.image-placeholder {
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  color: #909399;
}

.image-placeholder p {
  margin-top: 8px;
  font-size: 13px;
}

.room-title-area {
  display: flex;
  flex-direction: column;
  gap: 16px;
  justify-content: center;
  padding: 16px 20px;
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.04) 0%, rgba(118, 75, 162, 0.04) 100%);
  border-radius: 10px;
  border: 1px solid rgba(102, 126, 234, 0.12);
}

.title-wrapper {
  display: flex;
  align-items: center;
  padding-bottom: 12px;
  border-bottom: 2px solid rgba(102, 126, 234, 0.15);
}

.room-title {
  font-size: 20px;
  font-weight: 700;
  color: #303133;
  margin: 0;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  line-height: 1.4;
}

.meta-wrapper {
  display: flex;
  align-items: center;
  gap: 12px;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 8px 12px;
  background: white;
  border-radius: 6px;
  transition: all 0.3s ease;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.05);
}

.meta-item:hover {
  transform: translateY(-2px);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.meta-icon {
  font-size: 16px;
  color: #909399;
  flex-shrink: 0;
}

.meta-icon.success {
  color: #67C23A;
}

.meta-icon.warning {
  color: #E6A23C;
}

.meta-icon.danger {
  color: #F56C6C;
}

.meta-text {
  font-size: 13px;
  color: #606266;
  font-weight: 500;
  white-space: nowrap;
}

.meta-text.success {
  color: #67C23A;
}

.meta-text.warning {
  color: #E6A23C;
}

.meta-text.danger {
  color: #F56C6C;
}

.meta-divider {
  width: 1px;
  height: 20px;
  background: linear-gradient(to bottom, rgba(102, 126, 234, 0) 0%, rgba(102, 126, 234, 0.3) 50%, rgba(102, 126, 234, 0) 100%);
}

/* 介绍区域 */
.room-description {
  flex: 1;
  margin-top: 6px;
}

.desc-title {
  display: flex;
  align-items: center;
  gap: 5px;
  font-size: 13px;
  font-weight: 600;
  color: #606266;
  margin: 0 0 8px 0;
}

.desc-title .el-icon {
  font-size: 16px;
  color: #667eea;
}

.desc-content {
  font-size: 13px;
  line-height: 1.5;
  color: #606266;
  margin: 0;
  padding: 10px;
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.03) 0%, rgba(118, 75, 162, 0.03) 100%);
  border-radius: 8px;
  border-left: 3px solid #667eea;
}

/* 统计区域 */
.room-stats {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 10px;
  padding: 12px;
  background: #f8f9fa;
  border-radius: 8px;
}

.room-stats .stat-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px;
  background: white;
  border-radius: 6px;
  transition: all 0.3s ease;
}

.room-stats .stat-item:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
}

.stat-icon {
  width: 36px;
  height: 36px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 18px;
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.1) 100%);
  color: #667eea;
  flex-shrink: 0;
}

.stat-icon.success {
  background: linear-gradient(135deg, rgba(103, 194, 58, 0.1) 0%, rgba(133, 206, 97, 0.1) 100%);
  color: #67C23A;
}

.stat-icon.warning {
  background: linear-gradient(135deg, rgba(230, 162, 60, 0.1) 0%, rgba(235, 181, 99, 0.1) 100%);
  color: #E6A23C;
}

.stat-content {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.room-stats .stat-label {
  font-size: 11px;
  color: #909399;
  font-weight: 500;
}

.room-stats .stat-value {
  font-size: 18px;
  font-weight: 700;
  color: #303133;
}

.room-stats .stat-value.success {
  background: linear-gradient(135deg, #67C23A 0%, #85CE61 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.room-stats .stat-value.warning {
  background: linear-gradient(135deg, #E6A23C 0%, #EBB563 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

/* 右侧宣传区域 */
.room-right-section {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

/* 使用提示卡片 */
.promo-card {
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.05) 0%, rgba(118, 75, 162, 0.05) 100%);
  border: 1px solid rgba(102, 126, 234, 0.15);
  border-radius: 10px;
  padding: 14px;
  flex: 1;
}

.promo-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 12px;
  padding-bottom: 10px;
  border-bottom: 2px solid rgba(102, 126, 234, 0.1);
}

.promo-icon {
  color: #667eea;
  font-size: 24px !important;
}

.promo-title {
  font-size: 14px;
  font-weight: 700;
  color: #303133;
  margin: 0;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.promo-list {
  list-style: none;
  padding: 0;
  margin: 0;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.promo-item {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  padding: 8px;
  background: white;
  border-radius: 6px;
  transition: all 0.3s ease;
}

.promo-item:hover {
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.08) 0%, rgba(118, 75, 162, 0.08) 100%);
  transform: translateX(3px);
}

.item-icon {
  font-size: 14px;
  color: #67C23A;
  flex-shrink: 0;
  margin-top: 2px;
}

.promo-item span {
  font-size: 12px;
  color: #606266;
  line-height: 1.5;
}

/* 清理占座提示 */
.cleanup-hint-alert {
  margin-bottom: 15px;
  border-radius: 8px;
  background-color: #e0f7fa;
  border-left: 4px solid #00bcd4;
  padding: 12px 15px;
}

.cleanup-hint-alert :deep(.el-alert__title) {
  font-size: 13px;
  color: #006064;
  font-weight: 500;
}

.cleanup-hint-alert :deep(.el-alert__icon) {
  color: #00bcd4;
  font-size: 16px;
  width: 16px;
}

.cleanup-hint-alert :deep(.el-alert__description) {
  font-size: 12px;
  color: #006064;
}

/* 注意事项卡片 */
.tips-card {
  display: flex;
  gap: 10px;
  padding: 12px;
  background: linear-gradient(135deg, rgba(230, 162, 60, 0.05) 0%, rgba(235, 181, 99, 0.05) 100%);
  border: 1px solid rgba(230, 162, 60, 0.2);
  border-radius: 10px;
  transition: all 0.3s ease;
}

.tips-card:hover {
  background: linear-gradient(135deg, rgba(230, 162, 60, 0.08) 0%, rgba(235, 181, 99, 0.08) 100%);
  box-shadow: 0 2px 12px rgba(230, 162, 60, 0.15);
}

.tips-icon {
  color: #E6A23C;
  flex-shrink: 0;
  font-size: 24px;
}

.tips-content {
  flex: 1;
}

.tips-title {
  font-size: 13px;
  font-weight: 600;
  color: #303133;
  margin: 0 0 6px 0;
}

.tips-text {
  font-size: 12px;
  color: #606266;
  line-height: 1.5;
  margin: 0;
}

.tips-text strong {
  color: #E6A23C;
  font-weight: 700;
}

/* 响应式设计 */
@media (max-width: 1024px) {
  .room-details-section {
    grid-template-columns: 1fr;
    padding: 12px;
  }
  
  .room-top-section {
    grid-template-columns: 1fr;
  }
  
  .room-image-wrapper {
    height: 180px;
  }
  
  .room-stats {
    grid-template-columns: 1fr;
  }
}
</style>
