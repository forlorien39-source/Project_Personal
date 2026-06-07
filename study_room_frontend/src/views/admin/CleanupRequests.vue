<template>
  <div class="page">
    <el-card shadow="hover">
      <template #header>
        <div class="card-header">
          <span>清理申请管理</span>
          <el-badge :value="pendingCount" :hidden="pendingCount === 0" class="badge">
            <el-button size="small" @click="loadRequests">刷新</el-button>
          </el-badge>
        </div>
      </template>
      
      <el-tabs v-model="activeTab" @tab-click="loadRequests">
        <el-tab-pane label="待处理" name="pending"></el-tab-pane>
        <el-tab-pane label="已受理" name="accepted"></el-tab-pane>
        <el-tab-pane label="已拒绝" name="rejected"></el-tab-pane>
      </el-tabs>
      
      <el-table :data="requests" v-loading="loading" stripe>
        <el-table-column prop="username" label="申请人" width="120" />
        <el-table-column prop="user_name" label="姓名" width="100" />
        <el-table-column label="座位信息" width="200">
          <template #default="scope">
            {{ scope.row.building }}-{{ scope.row.floor }}楼-{{ scope.row.study_room_name }}-{{ scope.row.seat_number }}
          </template>
        </el-table-column>
        <el-table-column prop="reason" label="申请原因" show-overflow-tooltip>
          <template #default="scope">
            {{ scope.row.reason || '无' }}
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="申请时间" width="160">
          <template #default="scope">
            {{ formatDateTime(scope.row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column prop="status_display" label="状态" width="100">
          <template #default="scope">
            <el-tag v-if="scope.row.status === 'pending'" type="warning">{{ scope.row.status_display }}</el-tag>
            <el-tag v-else-if="scope.row.status === 'accepted'" type="success">{{ scope.row.status_display }}</el-tag>
            <el-tag v-else type="info">{{ scope.row.status_display }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column v-if="activeTab !== 'pending'" prop="handler_name" label="处理人" width="100" />
        <el-table-column v-if="activeTab !== 'pending'" prop="handler_note" label="处理备注" show-overflow-tooltip>
          <template #default="scope">
            {{ scope.row.handler_note || '无' }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="180" fixed="right">
          <template #default="scope">
            <el-button
              v-if="scope.row.status === 'pending'"
              type="success"
              size="small"
              @click="handleAccept(scope.row)"
            >
              受理
            </el-button>
            <el-button
              v-if="scope.row.status === 'pending'"
              type="danger"
              size="small"
              @click="handleReject(scope.row)"
            >
              拒绝
            </el-button>
          </template>
        </el-table-column>
      </el-table>
      
      <el-empty v-if="requests.length === 0 && !loading" description="暂无申请记录" />
    </el-card>
    
    <!-- 处理对话框 -->
    <el-dialog v-model="handleDialogVisible" :title="handleType === 'accept' ? '受理申请' : '拒绝申请'" width="500px">
      <el-form :model="handleForm" ref="handleFormRef" label-width="100px">
        <el-form-item label="申请人">
          <el-input :value="currentRequest.user_name" disabled />
        </el-form-item>
        
        <el-form-item label="座位">
          <el-input :value="`${currentRequest.building}-${currentRequest.floor}楼-${currentRequest.study_room_name}-${currentRequest.seat_number}`" disabled />
        </el-form-item>
        
        <el-form-item label="申请原因">
          <el-input :value="currentRequest.reason || '无'" type="textarea" :rows="2" disabled />
        </el-form-item>
        
        <el-form-item :label="handleType === 'accept' ? '处理备注' : '拒绝原因'">
          <el-input
            v-model="handleForm.handler_note"
            type="textarea"
            :rows="4"
            :placeholder="handleType === 'accept' ? '填写处理备注（可选）' : '请说明拒绝原因'"
          />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="handleDialogVisible = false">取消</el-button>
        <el-button 
          :type="handleType === 'accept' ? 'success' : 'danger'" 
          @click="submitHandle" 
          :loading="handleLoading"
        >
          确定{{ handleType === 'accept' ? '受理' : '拒绝' }}
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, onMounted, computed } from 'vue'
import { ElMessage } from 'element-plus'
import { getCleanupRequests, acceptCleanupRequest, rejectCleanupRequest } from '@/api'
import { formatDateTime } from '@/utils/datetime'

export default {
  name: 'AdminCleanupRequests',
  setup() {
    const loading = ref(false)
    const activeTab = ref('pending')
    const requests = ref([])
    
    const handleDialogVisible = ref(false)
    const handleLoading = ref(false)
    const handleType = ref('accept') // accept or reject
    const currentRequest = ref({})
    const handleFormRef = ref(null)
    const handleForm = ref({
      handler_note: ''
    })
    
    // 待处理数量
    const pendingCount = computed(() => {
      return requests.value.filter(r => r.status === 'pending').length
    })
    
    // 加载清理申请列表
    const loadRequests = async () => {
      loading.value = true
      try {
        const res = await getCleanupRequests({ status: activeTab.value })
        requests.value = res.data
      } catch (error) {
        console.error('加载申请列表失败:', error)
      } finally {
        loading.value = false
      }
    }
    
    // 受理
    const handleAccept = (request) => {
      currentRequest.value = request
      handleType.value = 'accept'
      handleForm.value = {
        handler_note: ''
      }
      handleDialogVisible.value = true
    }
    
    // 拒绝
    const handleReject = (request) => {
      currentRequest.value = request
      handleType.value = 'reject'
      handleForm.value = {
        handler_note: ''
      }
      handleDialogVisible.value = true
    }
    
    // 提交处理
    const submitHandle = async () => {
      handleLoading.value = true
      
      try {
        const data = {
          handler_note: handleForm.value.handler_note
        }
        
        if (handleType.value === 'accept') {
          await acceptCleanupRequest(currentRequest.value.id, data)
          ElMessage.success('已受理该申请')
        } else {
          await rejectCleanupRequest(currentRequest.value.id, data)
          ElMessage.success('已拒绝该申请')
        }
        
        handleDialogVisible.value = false
        loadRequests()
      } catch (error) {
        console.error('处理失败:', error)
      } finally {
        handleLoading.value = false
      }
    }
    
    onMounted(() => {
      loadRequests()
    })
    
    return {
      loading,
      activeTab,
      requests,
      pendingCount,
      handleDialogVisible,
      handleLoading,
      handleType,
      currentRequest,
      handleForm,
      handleFormRef,
      loadRequests,
      handleAccept,
      handleReject,
      submitHandle,
      formatDateTime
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

.badge {
  margin-left: auto;
}
</style>
