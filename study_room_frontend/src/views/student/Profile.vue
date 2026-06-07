<template>
  <div class="page">
    <el-row :gutter="20">
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <el-icon><User /></el-icon>
              <span>个人信息</span>
            </div>
          </template>
          
          <el-descriptions :column="1" border>
            <el-descriptions-item label="用户名">{{ user.username }}</el-descriptions-item>
            <el-descriptions-item label="姓名">{{ user.name || '-' }}</el-descriptions-item>
            <el-descriptions-item label="角色">
              <el-tag>{{ user.role === 'student' ? '学生' : '管理员' }}</el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="手机号">{{ user.phone || '-' }}</el-descriptions-item>
            <el-descriptions-item label="邮箱">{{ user.email || '-' }}</el-descriptions-item>
            <el-descriptions-item label="信用分">
              <el-tag :type="getCreditScoreType(user.credit_score)">
                {{ user.credit_score || 100 }} 分
              </el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="违规次数">
              <el-tag :type="user.violation_count > 0 ? 'danger' : 'success'">
                {{ user.violation_count }} 次
              </el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="账号状态">
              <el-tag :type="user.is_banned ? 'danger' : 'success'">
                {{ user.is_banned ? '已禁用' : '正常' }}
              </el-tag>
            </el-descriptions-item>
          </el-descriptions>
        </el-card>
      </el-col>
      
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <el-icon><Warning /></el-icon>
              <span>违规记录</span>
            </div>
          </template>
          
          <el-table :data="violations" v-loading="loading" max-height="400">
            <el-table-column prop="violation_type" label="违规类型" width="120">
              <template #default="scope">
                <span v-if="scope.row.violation_type === 'no_show'">未签到</span>
                <span v-else-if="scope.row.violation_type === 'late'">迟到</span>
                <span v-else>早退</span>
              </template>
            </el-table-column>
            <el-table-column prop="description" label="描述" />
            <el-table-column prop="created_at" label="时间" width="180">
              <template #default="scope">
                {{ formatDateTime(scope.row.created_at) }}
              </template>
            </el-table-column>
          </el-table>
          
          <el-empty v-if="violations.length === 0 && !loading" description="暂无违规记录" />
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import { getViolations, getCurrentUser } from '@/api'
import { formatDateTime } from '@/utils/datetime'

export default {
  name: 'StudentProfile',
  setup() {
    const loading = ref(false)
    const user = ref(JSON.parse(localStorage.getItem('user') || '{}'))
    const violations = ref([])
    
    // 加载用户信息（刷新信用分等）
    const loadUserInfo = async () => {
      try {
        const res = await getCurrentUser()
        user.value = res.data
        // 更新本地存储的用户信息
        localStorage.setItem('user', JSON.stringify(res.data))
      } catch (error) {
        console.error('加载用户信息失败:', error)
      }
    }
    
    // 加载违规记录
    const loadViolations = async () => {
      loading.value = true
      try {
        const res = await getViolations()
        violations.value = res.data
      } catch (error) {
        console.error('加载违规记录失败:', error)
      } finally {
        loading.value = false
      }
    }
    
    // 获取信用分类型
    const getCreditScoreType = (score) => {
      if (!score) score = 100
      if (score >= 90) return 'success'
      if (score >= 70) return 'warning'
      return 'danger'
    }
    
    onMounted(() => {
      loadUserInfo()  // 先刷新用户信息
      loadViolations()
    })
    
    return {
      loading,
      user,
      violations,
      formatDateTime,
      getCreditScoreType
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
  align-items: center;
  gap: 8px;
  font-size: 18px;
  font-weight: bold;
}
</style>
