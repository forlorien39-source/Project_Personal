<template>
  <div class="page">
    <el-card shadow="hover">
      <template #header>
        <div class="card-header">
          <span>预约管理</span>
        </div>
      </template>
      
      <!-- 筛选区 -->
      <el-form :inline="true" class="search-form">
        <el-form-item label="学号">
          <el-input
            v-model="filters.username"
            placeholder="输入学号"
            clearable
            @clear="loadBookings"
            @keyup.enter="loadBookings"
            style="width: 180px"
          />
        </el-form-item>
        
        <el-form-item label="状态">
          <el-select v-model="filters.status" placeholder="全部" clearable @change="loadBookings">
            <el-option label="全部" value="" />
            <el-option label="待签到" value="pending" />
            <el-option label="已签到" value="confirmed" />
            <el-option label="已完成" value="completed" />
            <el-option label="已取消" value="cancelled" />
            <el-option label="爽约" value="no_show" />
          </el-select>
        </el-form-item>
        
        <el-form-item label="日期">
          <el-date-picker
            v-model="filters.date"
            type="date"
            placeholder="选择日期"
            value-format="YYYY-MM-DD"
            clearable
            @change="loadBookings"
            style="width: 180px"
          />
        </el-form-item>
        
        <el-form-item>
          <el-button type="primary" @click="loadBookings" icon="Search">查询</el-button>
          <el-button @click="resetFilters" icon="Refresh">重置</el-button>
        </el-form-item>
      </el-form>
      
      <!-- 预约列表 -->
      <el-table
        :data="bookings"
        v-loading="loading"
        stripe
        style="width: 100%"
      >
        <el-table-column prop="username" label="学号" width="120" />
        <el-table-column prop="user_name" label="姓名" width="100" />
        <el-table-column label="自习室" width="150">
          <template #default="{ row }">
            {{ row.building }} {{ row.study_room_name }}
          </template>
        </el-table-column>
        <el-table-column prop="seat_number" label="座位" width="80" />
        <el-table-column prop="booking_date" label="日期" width="110" />
        <el-table-column label="时间" width="160">
          <template #default="{ row }">
            {{ row.start_time?.slice(0, 5) }} - {{ row.end_time?.slice(0, 5) }}
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)" size="small">
              {{ getStatusText(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="临时离开" width="100">
          <template #default="{ row }">
            <el-tag v-if="row.is_temp_leave" type="warning" size="small">
              离开中 ({{ row.temp_leave_count }}次)
            </el-tag>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column label="签到时间" width="110">
          <template #default="{ row }">
            {{ row.check_in_time ? row.check_in_time.slice(0, 5) : '-' }}
          </template>
        </el-table-column>
        <el-table-column label="签退时间" width="110">
          <template #default="{ row }">
            {{ row.check_out_time ? row.check_out_time.slice(0, 5) : '-' }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="80" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" size="small" @click="viewDetail(row)">详情</el-button>
          </template>
        </el-table-column>
      </el-table>
      
      <!-- 分页 -->
      <el-pagination
        v-if="total > 0"
        class="pagination"
        background
        layout="total, prev, pager, next, sizes"
        :total="total"
        :page-size="pageSize"
        :page-sizes="[10, 20, 50, 100]"
        @size-change="handleSizeChange"
        @current-change="handlePageChange"
      />
    </el-card>
    
    <!-- 预约详情对话框 -->
    <el-dialog
      v-model="detailDialogVisible"
      title="预约详情"
      width="600px"
    >
      <el-descriptions :column="2" border v-if="currentBooking">
        <el-descriptions-item label="学号">{{ currentBooking.username }}</el-descriptions-item>
        <el-descriptions-item label="姓名">{{ currentBooking.user_name }}</el-descriptions-item>
        <el-descriptions-item label="自习室" :span="2">
          {{ currentBooking.building }} {{ currentBooking.floor }}楼 {{ currentBooking.study_room_name }}
        </el-descriptions-item>
        <el-descriptions-item label="座位">{{ currentBooking.seat_number }}</el-descriptions-item>
        <el-descriptions-item label="日期">{{ currentBooking.booking_date }}</el-descriptions-item>
        <el-descriptions-item label="开始时间">{{ currentBooking.start_time }}</el-descriptions-item>
        <el-descriptions-item label="结束时间">{{ currentBooking.end_time }}</el-descriptions-item>
        <el-descriptions-item label="状态" :span="2">
          <el-tag :type="getStatusType(currentBooking.status)">
            {{ getStatusText(currentBooking.status) }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="签到时间">
          {{ currentBooking.check_in_time || '-' }}
        </el-descriptions-item>
        <el-descriptions-item label="签退时间">
          {{ currentBooking.check_out_time || '-' }}
        </el-descriptions-item>
        <el-descriptions-item label="临时离开次数">
          {{ currentBooking.temp_leave_count }}次
        </el-descriptions-item>
        <el-descriptions-item label="当前状态">
          <el-tag v-if="currentBooking.is_temp_leave" type="warning">临时离开中</el-tag>
          <span v-else>-</span>
        </el-descriptions-item>
        <el-descriptions-item label="创建时间" :span="2">
          {{ formatDate(currentBooking.created_at) }}
        </el-descriptions-item>
      </el-descriptions>
      
      <template #footer>
        <el-button @click="detailDialogVisible = false">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getBookings } from '@/api'

export default {
  name: 'AdminBookings',
  setup() {
    const loading = ref(false)
    const bookings = ref([])
    const total = ref(0)
    const pageSize = ref(20)
    const currentPage = ref(1)
    
    const filters = reactive({
      username: '',
      status: '',
      date: ''
    })
    
    // 详情对话框
    const detailDialogVisible = ref(false)
    const currentBooking = ref(null)
    
    // 加载预约列表
    const loadBookings = async () => {
      loading.value = true
      try {
        const params = {}
        
        if (filters.username) {
          // 需要通过用户名查找用户ID
          // 这里直接使用username筛选，后端需要支持
          params.search = filters.username
        }
        
        if (filters.status) {
          params.status = filters.status
        }
        
        if (filters.date) {
          params.date = filters.date
        }
        
        const res = await getBookings(params)
        bookings.value = res.data
        total.value = res.data.length
      } catch (error) {
        console.error('加载预约列表失败:', error)
        ElMessage.error('加载预约列表失败')
      } finally {
        loading.value = false
      }
    }
    
    // 重置筛选
    const resetFilters = () => {
      filters.username = ''
      filters.status = ''
      filters.date = ''
      loadBookings()
    }
    
    // 分页
    const handleSizeChange = (val) => {
      pageSize.value = val
      loadBookings()
    }
    
    const handlePageChange = (val) => {
      currentPage.value = val
      loadBookings()
    }
    
    // 查看详情
    const viewDetail = (row) => {
      currentBooking.value = row
      detailDialogVisible.value = true
    }
    
    // 工具方法
    const getStatusType = (status) => {
      const types = {
        pending: 'warning',
        confirmed: 'success',
        completed: 'info',
        cancelled: 'info',
        no_show: 'danger'
      }
      return types[status] || 'info'
    }
    
    const getStatusText = (status) => {
      const texts = {
        pending: '待签到',
        confirmed: '已签到',
        completed: '已完成',
        cancelled: '已取消',
        no_show: '爽约'
      }
      return texts[status] || status
    }
    
    const formatDate = (dateStr) => {
      if (!dateStr) return '-'
      const date = new Date(dateStr)
      return date.toLocaleString('zh-CN', {
        year: 'numeric',
        month: '2-digit',
        day: '2-digit',
        hour: '2-digit',
        minute: '2-digit'
      })
    }
    
    onMounted(() => {
      loadBookings()
    })
    
    return {
      loading,
      bookings,
      total,
      pageSize,
      currentPage,
      filters,
      detailDialogVisible,
      currentBooking,
      loadBookings,
      resetFilters,
      handleSizeChange,
      handlePageChange,
      viewDetail,
      getStatusType,
      getStatusText,
      formatDate
    }
  }
}
</script>

<style scoped>
.page {
  width: 100%;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.search-form {
  margin-bottom: 20px;
}

.pagination {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}
</style>
