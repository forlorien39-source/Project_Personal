<template>
  <div class="page">
    <el-card shadow="hover">
      <template #header>
        <div class="card-header">
          <span>学生管理</span>
          <el-button type="primary" @click="showAddDialog">新增学生</el-button>
        </div>
      </template>
      
      <!-- 搜索筛选区 -->
      <el-form :inline="true" class="search-form">
        <el-form-item label="搜索">
          <el-input
            v-model="searchText"
            placeholder="输入学号或姓名"
            clearable
            @clear="handleSearch"
            @keyup.enter="handleSearch"
            style="width: 240px"
          >
            <template #append>
              <el-button icon="Search" @click="handleSearch" />
            </template>
          </el-input>
        </el-form-item>
        
        <el-form-item label="状态">
          <el-select v-model="filters.status" placeholder="全部" clearable @change="loadStudents">
            <el-option label="全部" value="" />
            <el-option label="正常" value="normal" />
            <el-option label="已禁用" value="banned" />
          </el-select>
        </el-form-item>
      </el-form>
      
      <!-- 学生列表 -->
      <el-table
        :data="students"
        v-loading="loading"
        stripe
        style="width: 100%"
      >
        <el-table-column prop="username" label="学号" width="120" />
        <el-table-column prop="name" label="姓名" width="120" />
        <el-table-column prop="phone" label="手机号" width="130">
          <template #default="{ row }">
            {{ row.phone || '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="email" label="邮箱" width="180">
          <template #default="{ row }">
            {{ row.email || '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="credit_score" label="信用分" width="90">
          <template #default="{ row }">
            <el-tag :type="getCreditScoreType(row.credit_score)" size="small">
              {{ row.credit_score }}分
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="violation_count" label="违规次数" width="100">
          <template #default="{ row }">
            <el-tag :type="row.violation_count > 0 ? 'danger' : 'success'" size="small">
              {{ row.violation_count }}次
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="is_banned" label="状态" width="100">
          <template #default="{ row }">
            <el-tag v-if="row.is_banned" type="danger" size="small">已禁用</el-tag>
            <el-tag v-else type="success" size="small">正常</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="注册时间" width="180">
          <template #default="{ row }">
            {{ formatDate(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="360" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" size="small" @click="viewStudent(row)">详情</el-button>
            <el-button type="warning" size="small" @click="editStudent(row)">编辑</el-button>
            <el-button type="info" size="small" @click="showCreditDialog(row)">调整信用分</el-button>
            <el-button
              v-if="row.is_banned"
              type="success"
              size="small"
              @click="toggleBanStatus(row)"
            >
              解禁
            </el-button>
            <el-button
              v-else
              type="danger"
              size="small"
              @click="toggleBanStatus(row)"
            >
              禁用
            </el-button>
            <el-button type="danger" size="small" @click="deleteStudent(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
    
    <!-- 新增/编辑学生对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="dialogTitle"
      width="500px"
      @close="resetForm"
    >
      <el-form :model="studentForm" :rules="formRules" ref="formRef" label-width="80px">
        <el-form-item label="学号" prop="username">
          <el-input
            v-model="studentForm.username"
            placeholder="请输入学号"
            :disabled="isEdit"
          />
        </el-form-item>
        <el-form-item label="密码" prop="password" v-if="!isEdit">
          <el-input
            v-model="studentForm.password"
            type="password"
            placeholder="请输入密码"
            show-password
          />
        </el-form-item>
        <el-form-item label="姓名" prop="name">
          <el-input v-model="studentForm.name" placeholder="请输入姓名" />
        </el-form-item>
        <el-form-item label="手机号" prop="phone">
          <el-input v-model="studentForm.phone" placeholder="请输入手机号" />
        </el-form-item>
        <el-form-item label="邮箱" prop="email">
          <el-input v-model="studentForm.email" placeholder="请输入邮箱" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitForm" :loading="submitting">确定</el-button>
      </template>
    </el-dialog>
    
    <!-- 调整信用分对话框 -->
    <el-dialog
      v-model="creditDialogVisible"
      title="调整信用分"
      width="450px"
      @close="resetCreditForm"
    >
      <el-form :model="creditForm" :rules="creditFormRules" ref="creditFormRef" label-width="100px">
        <el-form-item label="学生">
          <el-input :value="creditForm.studentName" disabled />
        </el-form-item>
        <el-form-item label="当前信用分">
          <el-tag :type="getCreditScoreType(creditForm.currentScore)" size="large">
            {{ creditForm.currentScore }}分
          </el-tag>
        </el-form-item>
        <el-form-item label="调整方式" prop="adjustType">
          <el-radio-group v-model="creditForm.adjustType">
            <el-radio value="set">直接设置</el-radio>
            <el-radio value="add">增加</el-radio>
            <el-radio value="subtract">减少</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item :label="getAdjustLabel()" prop="score">
          <el-input-number
            v-model="creditForm.score"
            :min="creditForm.adjustType === 'set' ? 0 : 1"
            :max="creditForm.adjustType === 'set' ? 100 : 50"
            :step="1"
            placeholder="请输入分数"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="预计结果">
          <el-tag :type="getCreditScoreType(calculateNewScore())" size="large">
            {{ calculateNewScore() }}分
          </el-tag>
        </el-form-item>
        <el-form-item label="调整原因" prop="reason">
          <el-input
            v-model="creditForm.reason"
            type="textarea"
            :rows="3"
            placeholder="请输入调整原因（选填）"
            maxlength="200"
            show-word-limit
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="creditDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitCreditAdjust" :loading="creditSubmitting">确定</el-button>
      </template>
    </el-dialog>
    
    <!-- 学生详情对话框 -->
    <el-dialog
      v-model="detailDialogVisible"
      title="学生详情"
      width="900px"
    >
      <el-descriptions :column="2" border v-if="currentStudent">
        <el-descriptions-item label="学号">{{ currentStudent.username }}</el-descriptions-item>
        <el-descriptions-item label="姓名">{{ currentStudent.name || '-' }}</el-descriptions-item>
        <el-descriptions-item label="手机号">{{ currentStudent.phone || '-' }}</el-descriptions-item>
        <el-descriptions-item label="邮箱">{{ currentStudent.email || '-' }}</el-descriptions-item>
        <el-descriptions-item label="信用分">
          <el-tag :type="getCreditScoreType(currentStudent.credit_score)">
            {{ currentStudent.credit_score }}分
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="违规次数">
          <el-tag :type="currentStudent.violation_count > 0 ? 'danger' : 'success'">
            {{ currentStudent.violation_count }}次
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="账号状态">
          <el-tag :type="currentStudent.is_banned ? 'danger' : 'success'">
            {{ currentStudent.is_banned ? '已禁用' : '正常' }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="禁用截止">
          {{ currentStudent.ban_until ? formatDate(currentStudent.ban_until) : '-' }}
        </el-descriptions-item>
        <el-descriptions-item label="注册时间" :span="2">
          {{ formatDate(currentStudent.created_at) }}
        </el-descriptions-item>
      </el-descriptions>
      
      <!-- 预约记录 -->
      <el-divider content-position="left">最近预约记录</el-divider>
      <el-table :data="studentBookings" size="small" max-height="300" v-loading="bookingsLoading">
        <el-table-column prop="booking_date" label="日期" width="110" />
        <el-table-column prop="study_room_name" label="自习室" width="120" />
        <el-table-column prop="seat_number" label="座位" width="80" />
        <el-table-column label="时间" width="160">
          <template #default="{ row }">
            {{ row.start_time?.slice(0, 5) }} - {{ row.end_time?.slice(0, 5) }}
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="90">
          <template #default="{ row }">
            <el-tag :type="getBookingStatusType(row.status)" size="small">
              {{ getBookingStatusText(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
      </el-table>
      
      <!-- 违规记录 -->
      <el-divider content-position="left">违规记录</el-divider>
      <el-table :data="studentViolations" size="small" max-height="300" v-loading="violationsLoading">
        <el-table-column prop="created_at" label="时间" width="180">
          <template #default="{ row }">
            {{ formatDate(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column prop="violation_type" label="违规类型" width="120" />
        <el-table-column prop="description" label="描述" />
      </el-table>
      
      <template #footer>
        <el-button @click="detailDialogVisible = false">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getUsers, createUser, deleteUser, getBookings, getViolations } from '@/api'
import { updateUser } from '@/api'

export default {
  name: 'AdminStudents',
  setup() {
    const loading = ref(false)
    const searchText = ref('')
    const filters = reactive({
      status: ''
    })
    const students = ref([])
    
    // 对话框相关
    const dialogVisible = ref(false)
    const dialogTitle = ref('新增学生')
    const isEdit = ref(false)
    const submitting = ref(false)
    const formRef = ref(null)
    const studentForm = reactive({
      id: null,
      username: '',
      password: '',
      name: '',
      phone: '',
      email: '',
      role: 'student'
    })
    
    // 表单验证规则
    const formRules = {
      username: [
        { required: true, message: '请输入学号', trigger: 'blur' },
        { pattern: /^\d{8}$/, message: '学号必须为8位数字', trigger: 'blur' }
      ],
      password: [
        { required: true, message: '请输入密码', trigger: 'blur' },
        { min: 6, message: '密码至少6位', trigger: 'blur' }
      ],
      name: [
        { required: true, message: '请输入姓名', trigger: 'blur' }
      ],
      phone: [
        { pattern: /^1[3-9]\d{9}$/, message: '手机号格式不正确', trigger: 'blur' }
      ],
      email: [
        { type: 'email', message: '邮箱格式不正确', trigger: 'blur' }
      ]
    }
    
    // 详情对话框相关
    const detailDialogVisible = ref(false)
    const currentStudent = ref(null)
    const studentBookings = ref([])
    const studentViolations = ref([])
    const bookingsLoading = ref(false)
    const violationsLoading = ref(false)
    
    // 信用分调整对话框相关
    const creditDialogVisible = ref(false)
    const creditSubmitting = ref(false)
    const creditFormRef = ref(null)
    const creditForm = reactive({
      studentId: null,
      studentName: '',
      currentScore: 100,
      adjustType: 'set',
      score: 100,
      reason: ''
    })
    
    // 信用分表单验证规则
    const creditFormRules = {
      adjustType: [
        { required: true, message: '请选择调整方式', trigger: 'change' }
      ],
      score: [
        { required: true, message: '请输入分数', trigger: 'blur' },
        { type: 'number', min: 0, max: 100, message: '分数范围为0-100', trigger: 'blur' }
      ]
    }
    
    // 加载学生列表
    const loadStudents = async () => {
      loading.value = true
      try {
        const params = {
          role: 'student'
        }
        
        if (searchText.value) {
          params.search = searchText.value
        }
        
        const res = await getUsers(params)
        let data = res.data
        
        // 根据状态筛选
        if (filters.status === 'normal') {
          data = data.filter(s => !s.is_banned)
        } else if (filters.status === 'banned') {
          data = data.filter(s => s.is_banned)
        }
        
        students.value = data
      } catch (error) {
        console.error('加载学生列表失败:', error)
        ElMessage.error('加载学生列表失败')
      } finally {
        loading.value = false
      }
    }
    
    // 搜索
    const handleSearch = () => {
      loadStudents()
    }
    
    // 显示新增对话框
    const showAddDialog = () => {
      dialogTitle.value = '新增学生'
      isEdit.value = false
      dialogVisible.value = true
    }
    
    // 编辑学生
    const editStudent = (row) => {
      dialogTitle.value = '编辑学生'
      isEdit.value = true
      Object.assign(studentForm, {
        id: row.id,
        username: row.username,
        name: row.name,
        phone: row.phone,
        email: row.email,
        role: 'student'
      })
      dialogVisible.value = true
    }
    
    // 提交表单
    const submitForm = async () => {
      if (!formRef.value) return
      
      await formRef.value.validate(async (valid) => {
        if (!valid) return
        
        submitting.value = true
        try {
          if (isEdit.value) {
            // 编辑学生
            await updateUser(studentForm.id, {
              name: studentForm.name,
              phone: studentForm.phone,
              email: studentForm.email
            })
            ElMessage.success('学生信息更新成功')
          } else {
            // 新增学生
            await createUser(studentForm)
            ElMessage.success('学生创建成功')
          }
          
          dialogVisible.value = false
          loadStudents()
        } catch (error) {
          console.error('操作失败:', error)
          ElMessage.error(error.response?.data?.message || '操作失败')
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
      Object.assign(studentForm, {
        id: null,
        username: '',
        password: '',
        name: '',
        phone: '',
        email: '',
        role: 'student'
      })
    }
    
    // 删除学生
    const deleteStudent = (row) => {
      ElMessageBox.confirm(
        `确定要删除学生「${row.name}（${row.username}）」吗？删除后无法恢复！`,
        '删除确认',
        {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        }
      ).then(async () => {
        try {
          await deleteUser(row.id)
          ElMessage.success('删除成功')
          loadStudents()
        } catch (error) {
          console.error('删除失败:', error)
          ElMessage.error('删除失败')
        }
      }).catch(() => {})
    }
    
    // 切换禁用状态
    const toggleBanStatus = (row) => {
      const action = row.is_banned ? '解禁' : '禁用'
      ElMessageBox.confirm(
        `确定要${action}学生「${row.name}（${row.username}）」吗？`,
        `${action}确认`,
        {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        }
      ).then(async () => {
        try {
          const banUntil = row.is_banned ? null : new Date(Date.now() + 7 * 24 * 60 * 60 * 1000).toISOString()
          await updateUser(row.id, {
            is_banned: !row.is_banned,
            ban_until: banUntil
          })
          ElMessage.success(`${action}成功`)
          loadStudents()
        } catch (error) {
          console.error(`${action}失败:`, error)
          ElMessage.error(`${action}失败`)
        }
      }).catch(() => {})
    }
    
    // 显示信用分调整对话框
    const showCreditDialog = (row) => {
      creditForm.studentId = row.id
      creditForm.studentName = `${row.name}（${row.username}）`
      creditForm.currentScore = row.credit_score
      creditForm.adjustType = 'set'
      creditForm.score = row.credit_score
      creditForm.reason = ''
      creditDialogVisible.value = true
    }
    
    // 获取调整标签
    const getAdjustLabel = () => {
      const labels = {
        set: '设置为',
        add: '增加',
        subtract: '减少'
      }
      return labels[creditForm.adjustType] || '分数'
    }
    
    // 计算新的信用分
    const calculateNewScore = () => {
      let newScore = creditForm.currentScore
      
      if (creditForm.adjustType === 'set') {
        newScore = creditForm.score
      } else if (creditForm.adjustType === 'add') {
        newScore = creditForm.currentScore + creditForm.score
      } else if (creditForm.adjustType === 'subtract') {
        newScore = creditForm.currentScore - creditForm.score
      }
      
      // 确保在0-100范围内
      return Math.max(0, Math.min(100, newScore))
    }
    
    // 提交信用分调整
    const submitCreditAdjust = async () => {
      if (!creditFormRef.value) return
      
      await creditFormRef.value.validate(async (valid) => {
        if (!valid) return
        
        creditSubmitting.value = true
        try {
          const newScore = calculateNewScore()
          
          await updateUser(creditForm.studentId, {
            credit_score: newScore
          })
          
          ElMessage.success('信用分调整成功')
          creditDialogVisible.value = false
          loadStudents()
        } catch (error) {
          console.error('信用分调整失败:', error)
          ElMessage.error(error.response?.data?.message || '信用分调整失败')
        } finally {
          creditSubmitting.value = false
        }
      })
    }
    
    // 重置信用分表单
    const resetCreditForm = () => {
      if (creditFormRef.value) {
        creditFormRef.value.resetFields()
      }
      Object.assign(creditForm, {
        studentId: null,
        studentName: '',
        currentScore: 100,
        adjustType: 'set',
        score: 100,
        reason: ''
      })
    }
    
    // 查看学生详情
    const viewStudent = async (row) => {
      currentStudent.value = row
      detailDialogVisible.value = true
      
      // 加载预约记录
      bookingsLoading.value = true
      try {
        const res = await getBookings({ user: row.id })
        studentBookings.value = res.data.slice(0, 10) // 只显示最近10条
      } catch (error) {
        console.error('加载预约记录失败:', error)
      } finally {
        bookingsLoading.value = false
      }
      
      // 加载违规记录
      violationsLoading.value = true
      try {
        const res = await getViolations({ user: row.id })
        studentViolations.value = res.data
      } catch (error) {
        console.error('加载违规记录失败:', error)
      } finally {
        violationsLoading.value = false
      }
    }
    
    // 工具方法
    const getCreditScoreType = (score) => {
      if (score >= 90) return 'success'
      if (score >= 70) return 'warning'
      return 'danger'
    }
    
    const getBookingStatusType = (status) => {
      const types = {
        pending: 'warning',
        confirmed: 'success',
        completed: 'info',
        cancelled: 'info',
        no_show: 'danger'
      }
      return types[status] || 'info'
    }
    
    const getBookingStatusText = (status) => {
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
    
    // 初始化
    onMounted(() => {
      loadStudents()
    })
    
    return {
      loading,
      searchText,
      filters,
      students,
      dialogVisible,
      dialogTitle,
      isEdit,
      submitting,
      formRef,
      studentForm,
      formRules,
      detailDialogVisible,
      currentStudent,
      studentBookings,
      studentViolations,
      bookingsLoading,
      violationsLoading,
      creditDialogVisible,
      creditSubmitting,
      creditFormRef,
      creditForm,
      creditFormRules,
      loadStudents,
      handleSearch,
      showAddDialog,
      editStudent,
      submitForm,
      resetForm,
      deleteStudent,
      toggleBanStatus,
      viewStudent,
      showCreditDialog,
      getAdjustLabel,
      calculateNewScore,
      submitCreditAdjust,
      resetCreditForm,
      getCreditScoreType,
      getBookingStatusType,
      getBookingStatusText,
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
</style>
