<template>
  <div class="page">
    <el-card shadow="hover">
      <template #header>
        <div class="card-header">
          <span>违规管理</span>
          <el-button type="primary" @click="showAddDialog">新增违规记录</el-button>
        </div>
      </template>
      
      <!-- 筛选区 -->
      <el-form :inline="true" class="search-form">
        <el-form-item label="学号">
          <el-input
            v-model="filters.username"
            placeholder="输入学号"
            clearable
            @clear="loadViolations"
            @keyup.enter="loadViolations"
            style="width: 180px"
          />
        </el-form-item>
        
        <el-form-item label="违规类型">
          <el-select v-model="filters.type" placeholder="全部" clearable @change="loadViolations">
            <el-option label="全部" value="" />
            <el-option label="未签到" value="no_show" />
            <el-option label="迟到" value="late" />
            <el-option label="早退" value="early_leave" />
            <el-option label="临时离开超时" value="temp_leave_timeout" />
          </el-select>
        </el-form-item>
        
        <el-form-item>
          <el-button type="primary" @click="loadViolations" icon="Search">查询</el-button>
          <el-button @click="resetFilters" icon="Refresh">重置</el-button>
        </el-form-item>
      </el-form>
      
      <!-- 违规列表 -->
      <el-table
        :data="violations"
        v-loading="loading"
        stripe
        style="width: 100%"
      >
        <el-table-column prop="username" label="学号" width="120" />
        <el-table-column prop="user_name" label="姓名" width="120" />
        <el-table-column prop="violation_type" label="违规类型" width="150">
          <template #default="{ row }">
            <el-tag :type="getViolationType(row.violation_type)" size="small">
              {{ getViolationText(row.violation_type) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="description" label="描述" min-width="250" />
        <el-table-column label="相关预约" width="120">
          <template #default="{ row }">
            <el-button
              v-if="row.booking"
              type="text"
              size="small"
              @click="viewBooking(row.booking)"
            >
              查看预约
            </el-button>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="记录时间" width="180">
          <template #default="{ row }">
            {{ formatDate(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="100" fixed="right">
          <template #default="{ row }">
            <el-button type="danger" size="small" @click="handleDeleteViolation(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
      
      <!-- 统计信息 -->
      <el-row :gutter="20" class="stats-row">
        <el-col :span="6">
          <el-statistic title="总违规次数" :value="total" />
        </el-col>
      </el-row>
    </el-card>
    
    <!-- 新增违规记录对话框 -->
    <el-dialog
      v-model="dialogVisible"
      title="新增违规记录"
      width="500px"
      @close="resetForm"
    >
      <el-form :model="violationForm" :rules="formRules" ref="formRef" label-width="100px">
        <el-form-item label="学生" prop="user">
          <el-select
            v-model="violationForm.user"
            placeholder="请选择学生"
            filterable
            remote
            :remote-method="searchUsers"
            :loading="userLoading"
            style="width: 100%"
          >
            <el-option
              v-for="user in users"
              :key="user.id"
              :label="`${user.name}（${user.username}）`"
              :value="user.id"
            />
          </el-select>
        </el-form-item>
        
        <el-form-item label="违规类型" prop="violation_type">
          <el-select v-model="violationForm.violation_type" placeholder="请选择" style="width: 100%">
            <el-option label="未签到" value="no_show" />
            <el-option label="迟到" value="late" />
            <el-option label="早退" value="early_leave" />
            <el-option label="临时离开超时" value="temp_leave_timeout" />
          </el-select>
        </el-form-item>
        
        <el-form-item label="扣除信用分" prop="penalty_score">
          <el-input-number
            v-model="violationForm.penalty_score"
            :min="0"
            :max="50"
            :step="1"
            placeholder="请输入扣除分数"
            style="width: 100%"
          />
          <div class="form-tip">
            请输入要扣除的信用分（0-50分），0表示不扣分
          </div>
        </el-form-item>
        
        <el-form-item label="描述" prop="description">
          <el-input
            v-model="violationForm.description"
            type="textarea"
            :rows="4"
            placeholder="请输入违规描述"
          />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitForm" :loading="submitting">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getViolations, createViolation, deleteViolation, getUsers } from '@/api'

export default {
  name: 'AdminViolations',
  setup() {
    const loading = ref(false)
    const violations = ref([])
    const total = ref(0)
    
    const filters = reactive({
      username: '',
      type: ''
    })
    
    // 对话框相关
    const dialogVisible = ref(false)
    const submitting = ref(false)
    const formRef = ref(null)
    const violationForm = reactive({
      user: null,
      violation_type: '',
      description: '',
      booking: null,
      penalty_score: 0  // 添加自定义扣分字段
    })
    
    // 用户列表
    const users = ref([])
    const userLoading = ref(false)
    
    // 表单验证规则
    const formRules = {
      user: [
        { required: true, message: '请选择学生', trigger: 'change' }
      ],
      violation_type: [
        { required: true, message: '请选择违规类型', trigger: 'change' }
      ],
      description: [
        { required: true, message: '请输入违规描述', trigger: 'blur' }
      ],
      penalty_score: [
        { type: 'number', min: 0, max: 50, message: '扣分范围为0-50分', trigger: 'blur' }
      ]
    }
    
    // 加载违规列表
    const loadViolations = async () => {
      loading.value = true
      try {
        const params = {}
        
        // 根据筛选条件加载
        const res = await getViolations(params)
        let data = res.data
        
        // 前端筛选（如果后端不支持）
        if (filters.username) {
          data = data.filter(v => v.username?.includes(filters.username))
        }
        
        if (filters.type) {
          data = data.filter(v => v.violation_type === filters.type)
        }
        
        violations.value = data
        total.value = data.length
      } catch (error) {
        console.error('加载违规列表失败:', error)
        ElMessage.error('加载违规列表失败')
      } finally {
        loading.value = false
      }
    }
    
    // 重置筛选
    const resetFilters = () => {
      filters.username = ''
      filters.type = ''
      loadViolations()
    }
    
    // 搜索用户
    const searchUsers = async (query) => {
      if (!query) {
        users.value = []
        return
      }
      
      userLoading.value = true
      try {
        const res = await getUsers({ role: 'student', search: query })
        users.value = res.data
      } catch (error) {
        console.error('搜索用户失败:', error)
      } finally {
        userLoading.value = false
      }
    }
    
    // 显示新增对话框
    const showAddDialog = () => {
      dialogVisible.value = true
      // 预加载一些学生
      searchUsers('')
    }
    
    // 提交表单
    const submitForm = async () => {
      if (!formRef.value) return
      
      await formRef.value.validate(async (valid) => {
        if (!valid) return
        
        submitting.value = true
        try {
          await createViolation(violationForm)
          ElMessage.success('违规记录创建成功')
          dialogVisible.value = false
          loadViolations()
        } catch (error) {
          console.error('创建失败:', error)
          ElMessage.error(error.response?.data?.message || '创建失败')
        } finally {
          submitting.value = false
        }
      })
    }
    
    // 重置表单
    const resetForm = () => {
      if (formRef.value) {
        formRef.value.resetFields()
      }
      Object.assign(violationForm, {
        user: null,
        violation_type: '',
        description: '',
        booking: null,
        penalty_score: 0  // 重置扣分
      })
    }
    
    // 删除违规记录
    const handleDeleteViolation = (row) => {
      ElMessageBox.confirm(
        `确定要删除该违规记录吗？\n学生：${row.user_name || '未知'}（${row.username || '未知'}）\n类型：${getViolationText(row.violation_type)}`,
        '删除确认',
        {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        }
      ).then(async () => {
        try {
          await deleteViolation(row.id)
          ElMessage.success('删除成功')
          loadViolations()
        } catch (error) {
          console.error('删除失败:', error)
          ElMessage.error('删除失败')
        }
      }).catch(() => {})
    }
    
    // 查看预约
    const viewBooking = (bookingId) => {
      ElMessage.info(`查看预约 ID: ${bookingId}`)
      // 这里可以跳转到预约管理页面或弹窗显示
    }
    
    // 工具方法
    const getViolationType = (type) => {
      const types = {
        no_show: 'danger',
        late: 'warning',
        early_leave: 'warning',
        temp_leave_timeout: 'warning'
      }
      return types[type] || 'info'
    }
    
    const getViolationText = (type) => {
      const texts = {
        no_show: '未签到',
        late: '迟到',
        early_leave: '早退',
        temp_leave_timeout: '临时离开超时'
      }
      return texts[type] || type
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
      loadViolations()
    })
    
    return {
      loading,
      violations,
      total,
      filters,
      dialogVisible,
      submitting,
      formRef,
      violationForm,
      formRules,
      users,
      userLoading,
      loadViolations,
      resetFilters,
      searchUsers,
      showAddDialog,
      submitForm,
      resetForm,
      handleDeleteViolation,
      viewBooking,
      getViolationType,
      getViolationText,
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

.stats-row {
  margin-top: 20px;
  padding-top: 20px;
  border-top: 1px solid #eee;
}

.form-tip {
  color: #909399;
  font-size: 12px;
  margin-top: 5px;
  line-height: 1.5;
}
</style>
