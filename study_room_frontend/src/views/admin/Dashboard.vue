<template>
  <div class="dashboard">
    <!-- 欢迎标语 -->
    <div class="welcome-banner">
      <div class="banner-content">
        <div>
          <h2 class="welcome-title">👋 欢迎回来，管理员！</h2>
          <p class="welcome-subtitle">今天是 {{ currentDate }}，祝您工作顺利！</p>
        </div>
        <div class="banner-actions">
          <div class="date-range-selector">
            <el-radio-group v-model="dateRange" @change="handleDateRangeChange" size="small">
              <el-radio-button label="today">当天</el-radio-button>
              <el-radio-button label="7days">近7天</el-radio-button>
            </el-radio-group>
          </div>
          <el-button 
            type="primary" 
            :icon="Download" 
            @click="exportToExcel"
            class="export-button"
          >
            导出Excel
          </el-button>
        </div>
      </div>
    </div>

    <!-- 核心指标卡片 -->
    <el-row :gutter="24" class="stats-row">
      <el-col :xs="12" :sm="12" :md="6">
        <div class="stats-card stats-card-1" @click="navigateTo('/admin/bookings')">
          <div class="stats-background">
            <el-icon class="bg-icon"><Tickets /></el-icon>
          </div>
          <div class="stats-content">
            <div class="stats-header">
              <el-icon class="stats-icon"><Tickets /></el-icon>
              <span class="stats-label">今日预约</span>
            </div>
            <div class="stats-value">{{ stats.today_bookings?.total || 0 }}</div>
            <div class="stats-footer">
              <span class="stats-trend up">↑ 较昨日</span>
            </div>
          </div>
        </div>
      </el-col>
      
      <el-col :xs="12" :sm="12" :md="6">
        <div class="stats-card stats-card-2" @click="navigateTo('/admin/study-rooms')">
          <div class="stats-background">
            <el-icon class="bg-icon"><School /></el-icon>
          </div>
          <div class="stats-content">
            <div class="stats-header">
              <el-icon class="stats-icon"><School /></el-icon>
              <span class="stats-label">自习室</span>
            </div>
            <div class="stats-value">{{ stats.rooms?.total_rooms || 0 }}</div>
            <div class="stats-footer">
              <span class="stats-desc">在线服务</span>
            </div>
          </div>
        </div>
      </el-col>
      
      <el-col :xs="12" :sm="12" :md="6">
        <div class="stats-card stats-card-3" @click="navigateTo('/admin/seats')">
          <div class="stats-background">
            <el-icon class="bg-icon"><Location /></el-icon>
          </div>
          <div class="stats-content">
            <div class="stats-header">
              <el-icon class="stats-icon"><Location /></el-icon>
              <span class="stats-label">座位总数</span>
            </div>
            <div class="stats-value">{{ stats.rooms?.total_seats || 0 }}</div>
            <div class="stats-footer">
              <span class="stats-desc">可用 {{ stats.rooms?.available_seats || 0 }} 个</span>
            </div>
          </div>
        </div>
      </el-col>
      
      <el-col :xs="12" :sm="12" :md="6">
        <div class="stats-card stats-card-4" @click="navigateTo('/admin/students')">
          <div class="stats-background">
            <el-icon class="bg-icon"><User /></el-icon>
          </div>
          <div class="stats-content">
            <div class="stats-header">
              <el-icon class="stats-icon"><User /></el-icon>
              <span class="stats-label">学生总数</span>
            </div>
            <div class="stats-value">{{ stats.users?.total_students || 0 }}</div>
            <div class="stats-footer">
              <span class="stats-desc">注册用户</span>
            </div>
          </div>
        </div>
      </el-col>
    </el-row>
    
    <!-- 今日预约详情 -->
    <el-row :gutter="24" class="detail-row">
      <el-col :span="24">
        <el-card shadow="hover" class="modern-card">
          <template #header>
            <div class="card-header">
              <div class="header-left">
                <el-icon class="header-icon"><Calendar /></el-icon>
                <span class="header-title">今日预约统计</span>
              </div>
              <el-button size="small" type="primary" link @click="navigateTo('/admin/bookings')">
                查看全部 <el-icon><ArrowRight /></el-icon>
              </el-button>
            </div>
          </template>
          
          <el-row :gutter="20" class="info-row">
            <el-col :xs="24" :sm="8">
              <div class="info-item info-item-warning">
                <div class="info-icon-wrapper">
                  <el-icon class="info-icon"><Clock /></el-icon>
                </div>
                <div class="info-details">
                  <div class="info-value">{{ stats.today_bookings?.pending || 0 }}</div>
                  <div class="info-label">待签到</div>
                </div>
              </div>
            </el-col>
            <el-col :xs="24" :sm="8">
              <div class="info-item info-item-success">
                <div class="info-icon-wrapper">
                  <el-icon class="info-icon"><CircleCheck /></el-icon>
                </div>
                <div class="info-details">
                  <div class="info-value">{{ stats.today_bookings?.confirmed || 0 }}</div>
                  <div class="info-label">已签到</div>
                </div>
              </div>
            </el-col>
            <el-col :xs="24" :sm="8">
              <div class="info-item info-item-primary">
                <div class="info-icon-wrapper">
                  <el-icon class="info-icon"><TrendCharts /></el-icon>
                </div>
                <div class="info-details">
                  <div class="info-value">{{ stats.rooms?.usage_rate || 0 }}%</div>
                  <div class="info-label">使用率</div>
                </div>
              </div>
            </el-col>
          </el-row>
        </el-card>
      </el-col>
    </el-row>
    
    <!-- 可视化图表 -->
    <el-row :gutter="24" class="charts-row">
      <!-- 高峰时段统计 -->
      <el-col :xs="24" :md="12">
        <el-card shadow="hover" class="modern-card chart-card">
          <template #header>
            <div class="card-header">
              <div class="header-left">
                <el-icon class="header-icon"><Histogram /></el-icon>
                <span class="header-title">高峰时段分析</span>
              </div>
              <el-tag type="info" size="small" effect="plain">近7天</el-tag>
            </div>
          </template>
          <div ref="peakHoursChart" class="chart-container"></div>
        </el-card>
      </el-col>
      
      <!-- 自习室使用率 -->
      <el-col :xs="24" :md="12">
        <el-card shadow="hover" class="modern-card chart-card">
          <template #header>
            <div class="card-header">
              <div class="header-left">
                <el-icon class="header-icon"><PieChart /></el-icon>
                <span class="header-title">自习室使用率</span>
              </div>
              <el-tag type="info" size="small" effect="plain">近7天</el-tag>
            </div>
          </template>
          <div ref="roomUsageChart" class="chart-container"></div>
        </el-card>
      </el-col>
    </el-row>
    
    <el-row :gutter="24">
      <!-- 预约趋势 -->
      <el-col :span="24">
        <el-card shadow="hover" class="modern-card chart-card">
          <template #header>
            <div class="card-header">
              <div class="header-left">
                <el-icon class="header-icon"><TrendCharts /></el-icon>
                <span class="header-title">预约趋势分析</span>
              </div>
              <el-tag type="info" size="small" effect="plain">近7天</el-tag>
            </div>
          </template>
          <div ref="dailyTrendChart" class="chart-container-large"></div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script>
import { ref, computed, onMounted, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Download } from '@element-plus/icons-vue'
import { getStatistics } from '@/api'
import * as echarts from 'echarts/core'
import { BarChart, LineChart } from 'echarts/charts'
import {
  TitleComponent,
  TooltipComponent,
  GridComponent,
  LegendComponent
} from 'echarts/components'
import { CanvasRenderer } from 'echarts/renderers'

// 注册必须的组件
echarts.use([
  TitleComponent,
  TooltipComponent,
  GridComponent,
  LegendComponent,
  BarChart,
  LineChart,
  CanvasRenderer
])

export default {
  name: 'AdminDashboard',
  setup() {
    const router = useRouter()
    const stats = ref({})
    const peakHoursChart = ref(null)
    const roomUsageChart = ref(null)
    const dailyTrendChart = ref(null)
    const dateRange = ref('today')
    
    let peakHoursChartInstance = null
    let roomUsageChartInstance = null
    let dailyTrendChartInstance = null
    
    // 当前日期
    const currentDate = computed(() => {
      const now = new Date()
      const options = { year: 'numeric', month: 'long', day: 'numeric', weekday: 'long' }
      return now.toLocaleDateString('zh-CN', options)
    })
    
    // 路由跳转
    const navigateTo = (path) => {
      router.push(path)
    }
    
    // 加载统计数据
    const loadStatistics = async () => {
      try {
        const res = await getStatistics()
        stats.value = res.data
        
        // 等待DOM更新后初始化图表
        await nextTick()
        initCharts()
      } catch (error) {
        console.error('加载统计数据失败:', error)
      }
    }
    
    // 初始化所有图表
    const initCharts = () => {
      initPeakHoursChart()
      initRoomUsageChart()
      initDailyTrendChart()
    }
    
    // 初始化高峰时段图表
    const initPeakHoursChart = () => {
      if (!peakHoursChart.value || !stats.value.peak_hours) return
      
      if (peakHoursChartInstance) {
        peakHoursChartInstance.dispose()
      }
      
      peakHoursChartInstance = echarts.init(peakHoursChart.value)
      
      const hours = stats.value.peak_hours.map(item => item.hour)
      const counts = stats.value.peak_hours.map(item => item.count)
      
      const option = {
        tooltip: {
          trigger: 'axis',
          axisPointer: {
            type: 'shadow'
          }
        },
        grid: {
          left: '3%',
          right: '4%',
          bottom: '3%',
          containLabel: true
        },
        xAxis: {
          type: 'category',
          data: hours,
          axisLabel: {
            rotate: 45,
            interval: 1
          }
        },
        yAxis: {
          type: 'value',
          name: '预约次数'
        },
        series: [
          {
            name: '预约数',
            type: 'bar',
            data: counts,
            itemStyle: {
              color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                { offset: 0, color: '#83bff6' },
                { offset: 0.5, color: '#188df0' },
                { offset: 1, color: '#188df0' }
              ])
            },
            emphasis: {
              itemStyle: {
                color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                  { offset: 0, color: '#2378f7' },
                  { offset: 0.7, color: '#2378f7' },
                  { offset: 1, color: '#83bff6' }
                ])
              }
            }
          }
        ]
      }
      
      peakHoursChartInstance.setOption(option)
    }
    
    // 初始化自习室使用率图表
    const initRoomUsageChart = () => {
      if (!roomUsageChart.value || !stats.value.room_usage_stats) return
      
      if (roomUsageChartInstance) {
        roomUsageChartInstance.dispose()
      }
      
      roomUsageChartInstance = echarts.init(roomUsageChart.value)
      
      const rooms = stats.value.room_usage_stats.map(item => item.name)
      const usageRates = stats.value.room_usage_stats.map(item => item.usage_rate)
      
      const option = {
        tooltip: {
          trigger: 'axis',
          axisPointer: {
            type: 'shadow'
          },
          formatter: '{b}: {c}%'
        },
        grid: {
          left: '3%',
          right: '4%',
          bottom: '3%',
          containLabel: true
        },
        xAxis: {
          type: 'value',
          name: '使用率(%)',
          max: 100
        },
        yAxis: {
          type: 'category',
          data: rooms,
          axisLabel: {
            interval: 0,
            formatter: function(value) {
              return value.length > 8 ? value.substr(0, 8) + '...' : value
            }
          }
        },
        series: [
          {
            name: '使用率',
            type: 'bar',
            data: usageRates,
            itemStyle: {
              color: function(params) {
                const value = params.value
                if (value < 30) return '#67c23a'
                if (value < 70) return '#e6a23c'
                return '#f56c6c'
              }
            },
            label: {
              show: true,
              position: 'right',
              formatter: '{c}%'
            }
          }
        ]
      }
      
      roomUsageChartInstance.setOption(option)
    }
    
    // 初始化预约趋势图表
    const initDailyTrendChart = () => {
      if (!dailyTrendChart.value || !stats.value.daily_bookings) return
      
      if (dailyTrendChartInstance) {
        dailyTrendChartInstance.dispose()
      }
      
      dailyTrendChartInstance = echarts.init(dailyTrendChart.value)
      
      const dates = stats.value.daily_bookings.map(item => item.date)
      const counts = stats.value.daily_bookings.map(item => item.count)
      
      const option = {
        tooltip: {
          trigger: 'axis'
        },
        grid: {
          left: '3%',
          right: '4%',
          bottom: '3%',
          containLabel: true
        },
        xAxis: {
          type: 'category',
          boundaryGap: false,
          data: dates
        },
        yAxis: {
          type: 'value',
          name: '预约数'
        },
        series: [
          {
            name: '预约数',
            type: 'line',
            smooth: true,
            data: counts,
            areaStyle: {
              color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                { offset: 0, color: 'rgba(103, 194, 58, 0.3)' },
                { offset: 1, color: 'rgba(103, 194, 58, 0.05)' }
              ])
            },
            itemStyle: {
              color: '#67c23a'
            },
            lineStyle: {
              width: 3,
              color: '#67c23a'
            }
          }
        ]
      }
      
      dailyTrendChartInstance.setOption(option)
    }
    
    // 窗口大小变化时重绘图表
    const handleResize = () => {
      if (peakHoursChartInstance) peakHoursChartInstance.resize()
      if (roomUsageChartInstance) roomUsageChartInstance.resize()
      if (dailyTrendChartInstance) dailyTrendChartInstance.resize()
    }
    
    // 日期范围切换
    const handleDateRangeChange = async (value) => {
      // 这里可以根据需要重新加载不同范围的统计数据
      // 目前后端接口可能只支持当天和近7天，所以这里只是切换显示
      await loadStatistics()
    }
    
    // 导出Excel
    const exportToExcel = async () => {
      try {
        console.log('开始导出Excel...')
        console.log('统计数据:', stats.value)
        
        if (!stats.value || Object.keys(stats.value).length === 0) {
          ElMessage.warning('暂无数据可导出，请先加载统计数据')
          return
        }
        
        // 动态导入 xlsx 库
        let XLSX
        try {
          // 尝试使用动态 import
          const xlsxModule = await import('xlsx')
          
          // xlsx 0.18.5 版本可能导出方式不同，尝试多种方式
          if (xlsxModule.default) {
            XLSX = xlsxModule.default
          } else if (xlsxModule.writeFile) {
            // 如果模块本身就有 writeFile，说明是 CommonJS 导出
            XLSX = xlsxModule
          } else {
            // 尝试使用 * 导入的内容
            XLSX = xlsxModule
          }
          
          // 如果还是没有 utils，尝试从模块中获取
          if (!XLSX.utils && xlsxModule.utils) {
            XLSX = xlsxModule
          }
          
          console.log('XLSX 库加载成功:', XLSX)
          console.log('XLSX 类型:', typeof XLSX)
          console.log('XLSX.utils:', XLSX.utils)
          console.log('XLSX.writeFile:', XLSX.writeFile)
        } catch (importError) {
          console.error('导入 xlsx 库失败:', importError)
          ElMessage.error('Excel导出功能加载失败，请确保已安装 xlsx 库。错误: ' + (importError.message || importError))
          return
        }
        
        // 检查XLSX是否可用
        if (!XLSX) {
          console.error('XLSX库未正确加载', XLSX)
          ElMessage.error('Excel导出功能未正确加载，请刷新页面重试')
          return
        }
        
        // 检查必要的工具函数
        if (!XLSX.utils || !XLSX.writeFile) {
          console.error('XLSX工具函数缺失', {
            hasUtils: !!XLSX.utils,
            hasWriteFile: !!XLSX.writeFile,
            XLSXKeys: Object.keys(XLSX)
          })
          ElMessage.error('Excel导出功能不完整，请重新安装 xlsx 库')
          return
        }
        
        const workbook = XLSX.utils.book_new()
        
        // 1. 核心指标
        const coreData = [
          ['核心指标'],
          ['今日预约总数', stats.value.today_bookings?.total || 0],
          ['待签到', stats.value.today_bookings?.pending || 0],
          ['已签到', stats.value.today_bookings?.confirmed || 0],
          ['自习室总数', stats.value.rooms?.total_rooms || 0],
          ['座位总数', stats.value.rooms?.total_seats || 0],
          ['可用座位', stats.value.rooms?.available_seats || 0],
          ['使用率', `${stats.value.rooms?.usage_rate || 0}%`],
          ['学生总数', stats.value.users?.total_students || 0]
        ]
        const coreSheet = XLSX.utils.aoa_to_sheet(coreData)
        XLSX.utils.book_append_sheet(workbook, coreSheet, '核心指标')
        
        // 2. 自习室使用情况
        if (stats.value.room_usage && stats.value.room_usage.length > 0) {
          const roomData = [
            ['自习室名称', '使用次数', '使用率']
          ]
          stats.value.room_usage.forEach(room => {
            roomData.push([room.name, room.count, `${room.usage_rate}%`])
          })
          const roomSheet = XLSX.utils.aoa_to_sheet(roomData)
          XLSX.utils.book_append_sheet(workbook, roomSheet, '自习室使用情况')
        }
        
        // 3. 高峰时段
        if (stats.value.peak_hours && stats.value.peak_hours.length > 0) {
          const peakData = [
            ['时段', '预约数量']
          ]
          stats.value.peak_hours.forEach(item => {
            peakData.push([`${item.hour}时`, item.count])
          })
          const peakSheet = XLSX.utils.aoa_to_sheet(peakData)
          XLSX.utils.book_append_sheet(workbook, peakSheet, '高峰时段')
        }
        
        // 4. 预约趋势
        if (stats.value.daily_bookings && stats.value.daily_bookings.length > 0) {
          const trendData = [
            ['日期', '预约数量']
          ]
          stats.value.daily_bookings.forEach(item => {
            trendData.push([item.date, item.count])
          })
          const trendSheet = XLSX.utils.aoa_to_sheet(trendData)
          XLSX.utils.book_append_sheet(workbook, trendSheet, '预约趋势')
        }
        
        // 生成文件名
        const dateStr = new Date().toISOString().split('T')[0].replace(/-/g, '')
        const rangeStr = dateRange.value === 'today' ? '当天' : '近7天'
        const filename = `数据统计_${rangeStr}_${dateStr}.xlsx`
        
        // 导出文件
        console.log('准备导出文件:', filename)
        XLSX.writeFile(workbook, filename)
        console.log('文件导出完成')
        ElMessage.success('Excel文件导出成功！')
      } catch (error) {
        console.error('导出Excel失败:', error)
        console.error('错误详情:', error.stack)
        ElMessage.error(`导出Excel失败: ${error.message || '未知错误'}`)
      }
    }
    
    onMounted(() => {
      loadStatistics()
      window.addEventListener('resize', handleResize)
    })
    
    return {
      Download,
      stats,
      currentDate,
      dateRange,
      navigateTo,
      peakHoursChart,
      roomUsageChart,
      dailyTrendChart,
      handleDateRangeChange,
      exportToExcel
    }
  }
}
</script>

<style scoped>
.dashboard {
  width: 100%;
}

/* 欢迎标语 */
.welcome-banner {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 32px 40px;
  border-radius: 16px;
  margin-bottom: 24px;
  box-shadow: 0 8px 24px rgba(102, 126, 234, 0.25);
  position: relative;
  overflow: hidden;
}

.banner-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.banner-actions {
  display: flex;
  align-items: center;
  gap: 16px;
}

.date-range-selector {
  background: rgba(255, 255, 255, 0.2);
  border-radius: 8px;
  padding: 4px;
}

.export-button {
  background: rgba(255, 255, 255, 0.2);
  border: 1px solid rgba(255, 255, 255, 0.3);
  color: white;
}

.export-button:hover {
  background: rgba(255, 255, 255, 0.3);
  border-color: rgba(255, 255, 255, 0.5);
}

.welcome-banner::before {
  content: '';
  position: absolute;
  top: -50%;
  right: -10%;
  width: 300px;
  height: 300px;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 50%;
  animation: float 6s ease-in-out infinite;
}

@keyframes float {
  0%, 100% { transform: translateY(0) rotate(0deg); }
  50% { transform: translateY(-20px) rotate(180deg); }
}

.welcome-title {
  color: white;
  font-size: 28px;
  font-weight: 600;
  margin: 0 0 8px 0;
  text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.1);
}

.welcome-subtitle {
  color: rgba(255, 255, 255, 0.9);
  font-size: 16px;
  margin: 0;
}

/* 统计卡片 */
.stats-row {
  margin-bottom: 24px;
}

.stats-card {
  background: white;
  border-radius: 16px;
  padding: 24px;
  position: relative;
  overflow: hidden;
  cursor: pointer;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

.stats-card:hover {
  transform: translateY(-8px);
  box-shadow: 0 12px 32px rgba(0, 0, 0, 0.15);
}

.stats-background {
  position: absolute;
  bottom: -30px;
  right: -30px;
  opacity: 0.1;
  transition: all 0.3s;
}

.stats-card:hover .stats-background {
  opacity: 0.15;
  transform: scale(1.1) rotate(10deg);
}

.bg-icon {
  font-size: 120px;
}

.stats-card-1 {
  background: linear-gradient(135deg, #667eea15 0%, #764ba215 100%);
  border-left: 4px solid #667eea;
}

.stats-card-2 {
  background: linear-gradient(135deg, #f093fb15 0%, #f5576c15 100%);
  border-left: 4px solid #f093fb;
}

.stats-card-3 {
  background: linear-gradient(135deg, #4facfe15 0%, #00f2fe15 100%);
  border-left: 4px solid #4facfe;
}

.stats-card-4 {
  background: linear-gradient(135deg, #43e97b15 0%, #38f9d715 100%);
  border-left: 4px solid #43e97b;
}

.stats-content {
  position: relative;
  z-index: 1;
}

.stats-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 16px;
}

.stats-icon {
  font-size: 24px;
  color: #667eea;
}

.stats-card-2 .stats-icon {
  color: #f093fb;
}

.stats-card-3 .stats-icon {
  color: #4facfe;
}

.stats-card-4 .stats-icon {
  color: #43e97b;
}

.stats-label {
  font-size: 14px;
  color: #606266;
  font-weight: 500;
}

.stats-value {
  font-size: 36px;
  font-weight: bold;
  color: #303133;
  margin-bottom: 12px;
  line-height: 1;
}

.stats-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.stats-trend {
  font-size: 12px;
  padding: 4px 8px;
  border-radius: 6px;
  background: #f0f9ff;
  color: #0284c7;
}

.stats-trend.up {
  background: #dcfce7;
  color: #16a34a;
}

.stats-desc {
  font-size: 13px;
  color: #909399;
}

/* 详情卡片 */
.detail-row {
  margin-bottom: 24px;
}

.modern-card {
  border-radius: 16px;
  border: none;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
  transition: all 0.3s;
}

.modern-card:hover {
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 12px;
}

.header-icon {
  font-size: 20px;
  color: #667eea;
}

.header-title {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

.info-row {
  margin-top: 20px;
}

.info-item {
  display: flex;
  align-items: center;
  padding: 24px;
  border-radius: 12px;
  transition: all 0.3s;
  margin-bottom: 16px;
}

.info-item:hover {
  transform: translateY(-4px);
}

.info-item-warning {
  background: linear-gradient(135deg, #fef3c715 0%, #fbbf2415 100%);
  border-left: 4px solid #f59e0b;
}

.info-item-success {
  background: linear-gradient(135deg, #d1fae515 0%, #10b98115 100%);
  border-left: 4px solid #10b981;
}

.info-item-primary {
  background: linear-gradient(135deg, #dbeafe15 0%, #3b82f615 100%);
  border-left: 4px solid #3b82f6;
}

.info-icon-wrapper {
  width: 60px;
  height: 60px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 20px;
}

.info-item-warning .info-icon-wrapper {
  background: #fef3c7;
}

.info-item-success .info-icon-wrapper {
  background: #d1fae5;
}

.info-item-primary .info-icon-wrapper {
  background: #dbeafe;
}

.info-icon {
  font-size: 28px;
}

.info-item-warning .info-icon {
  color: #f59e0b;
}

.info-item-success .info-icon {
  color: #10b981;
}

.info-item-primary .info-icon {
  color: #3b82f6;
}

.info-details {
  flex: 1;
}

.info-value {
  font-size: 32px;
  font-weight: bold;
  color: #303133;
  margin-bottom: 4px;
  line-height: 1;
}

.info-label {
  font-size: 14px;
  color: #909399;
  font-weight: 500;
}

/* 图表区域 */
.charts-row {
  margin-bottom: 24px;
}

.chart-card {
  min-height: 450px;
}

.chart-container {
  width: 100%;
  height: 350px;
  margin-top: 20px;
}

.chart-container-large {
  width: 100%;
  height: 400px;
  margin-top: 20px;
}

/* 响应式优化 */
@media (max-width: 768px) {
  .welcome-banner {
    padding: 24px;
  }
  
  .welcome-title {
    font-size: 22px;
  }
  
  .welcome-subtitle {
    font-size: 14px;
  }
  
  .stats-card {
    margin-bottom: 16px;
  }
  
  .stats-value {
    font-size: 28px;
  }
  
  .info-item {
    margin-bottom: 12px;
  }
  
  .chart-container,
  .chart-container-large {
    height: 300px;
  }
}
</style>
