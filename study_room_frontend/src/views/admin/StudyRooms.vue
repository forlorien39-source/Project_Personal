<template>
  <div class="page">
    <el-card shadow="hover">
      <template #header>
        <div class="card-header">
          <span>自习室管理</span>
          <el-button type="primary" @click="showAddDialog">添加自习室</el-button>
        </div>
      </template>
      
      <el-table :data="studyRooms" v-loading="loading" stripe>
        <el-table-column prop="building" label="楼栋" width="100" />
        <el-table-column prop="floor" label="楼层" width="80" />
        <el-table-column prop="name" label="自习室名称" />
        <el-table-column prop="total_seats" label="总座位数" width="100" />
        <el-table-column prop="available_seats" label="可用座位" width="100" />
        <el-table-column prop="description" label="描述" />
        <el-table-column label="状态" width="80">
          <template #default="scope">
            <el-tag :type="scope.row.is_active ? 'success' : 'danger'">
              {{ scope.row.is_active ? '启用' : '禁用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="280">
          <template #default="scope">
            <el-button 
              :type="scope.row.is_active ? 'warning' : 'success'" 
              size="small" 
              @click="handleToggleStatus(scope.row)"
            >
              {{ scope.row.is_active ? '禁用' : '启用' }}
            </el-button>
            <el-button type="primary" size="small" @click="handleEdit(scope.row)">编辑</el-button>
            <el-button type="danger" size="small" @click="handleDelete(scope.row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
    
    <!-- 添加/编辑自习室对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="dialogTitle"
      width="500px"
      @close="resetForm"
    >
      <el-form :model="studyRoomForm" :rules="formRules" ref="formRef" label-width="90px">
        <el-form-item label="楼栋" prop="building">
          <el-input v-model="studyRoomForm.building" placeholder="请输入楼栋（如：A栋）" />
        </el-form-item>
        
        <el-form-item label="楼层" prop="floor">
          <el-input-number
            v-model="studyRoomForm.floor"
            :min="1"
            :max="50"
            placeholder="请输入楼层"
            style="width: 100%"
          />
        </el-form-item>
        
        <el-form-item label="自习室名称" prop="name">
          <el-input v-model="studyRoomForm.name" placeholder="请输入自习室名称" />
        </el-form-item>
        
        <el-form-item label="座位数量" prop="seat_count">
          <el-input-number
            v-model="studyRoomForm.seat_count"
            :min="0"
            :max="200"
            placeholder="请输入座位数量"
            style="width: 100%"
          />
          <div style="margin-top: 5px; color: #909399; font-size: 12px;">
            提示：设置后将自动创建相应数量的座位，座位号为001~{{ String(studyRoomForm.seat_count).padStart(3, '0') }}
          </div>
        </el-form-item>
        
        <el-form-item label="描述" prop="description">
          <el-input
            v-model="studyRoomForm.description"
            type="textarea"
            :rows="3"
            placeholder="请输入自习室描述（可选）"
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
import { getStudyRooms, createStudyRoom, updateStudyRoom, deleteStudyRoom, toggleStudyRoomStatus } from '@/api'

export default {
  name: 'AdminStudyRooms',
  setup() {
    const loading = ref(false)
    const dialogVisible = ref(false)
    const dialogTitle = ref('添加自习室')
    const isEdit = ref(false)
    const submitting = ref(false)
    const studyRooms = ref([])
    const formRef = ref(null)
    
    // 表单数据
    const studyRoomForm = reactive({
      id: null,
      building: '',
      floor: 1,
      name: '',
      seat_count: 0,
      description: ''
    })
    
    // 表单验证规则
    const formRules = {
      building: [
        { required: true, message: '请输入楼栋', trigger: 'blur' }
      ],
      floor: [
        { required: true, message: '请输入楼层', trigger: 'blur' }
      ],
      name: [
        { required: true, message: '请输入自习室名称', trigger: 'blur' }
      ],
      seat_count: [
        { type: 'number', min: 0, max: 200, message: '座位数量应在0-200之间', trigger: 'blur' }
      ]
    }
    
    // 加载自习室列表
    const loadStudyRooms = async () => {
      loading.value = true
      try {
        const res = await getStudyRooms()
        studyRooms.value = res.data
      } catch (error) {
        console.error('加载失败:', error)
        ElMessage.error('加载自习室列表失败')
      } finally {
        loading.value = false
      }
    }
    
    // 显示添加对话框
    const showAddDialog = () => {
      dialogTitle.value = '添加自习室'
      isEdit.value = false
      dialogVisible.value = true
    }
    
    // 编辑自习室
    const handleEdit = (row) => {
      dialogTitle.value = '编辑自习室'
      isEdit.value = true
      Object.assign(studyRoomForm, {
        id: row.id,
        building: row.building,
        floor: row.floor,
        name: row.name,
        seat_count: 0, // 编辑时不允许修改座位数量
        description: row.description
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
            // 编辑自习室
            await updateStudyRoom(studyRoomForm.id, {
              building: studyRoomForm.building,
              floor: studyRoomForm.floor,
              name: studyRoomForm.name,
              description: studyRoomForm.description
            })
            ElMessage.success('自习室更新成功')
          } else {
            // 添加自习室
            await createStudyRoom(studyRoomForm)
            ElMessage.success(
              studyRoomForm.seat_count > 0 
                ? `自习室创建成功，已自动创建${studyRoomForm.seat_count}个座位` 
                : '自习室创建成功'
            )
          }
          
          dialogVisible.value = false
          loadStudyRooms()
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
      Object.assign(studyRoomForm, {
        id: null,
        building: '',
        floor: 1,
        name: '',
        seat_count: 0,
        description: ''
      })
    }
    
    // 删除自习室
    const handleDelete = async (row) => {
      ElMessageBox.confirm(
        `确定要删除自习室「${row.building} ${row.floor}楼 ${row.name}」吗？\n删除后将同时删除其下所有座位！`,
        '删除确认',
        {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        }
      ).then(async () => {
        try {
          await deleteStudyRoom(row.id)
          ElMessage.success('删除成功')
          loadStudyRooms()
        } catch (error) {
          console.error('删除失败:', error)
          ElMessage.error('删除失败')
        }
      }).catch(() => {})
    }
    
    // 切换自习室状态
    const handleToggleStatus = async (row) => {
      const action = row.is_active ? '禁用' : '启用'
      const tip = row.is_active 
        ? `禁用后，学生将无法查看和预约该自习室的座位，适用于自习室维修等场景。` 
        : `启用后，学生可以正常预约该自习室的座位。`
      
      ElMessageBox.confirm(
        `确定要${action}自习室「${row.building} ${row.floor}楼 ${row.name}」吗？\n${tip}`,
        `${action}确认`,
        {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        }
      ).then(async () => {
        try {
          await toggleStudyRoomStatus(row.id)
          ElMessage.success(`${action}成功`)
          loadStudyRooms()
        } catch (error) {
          console.error(`${action}失败:`, error)
          ElMessage.error(`${action}失败`)
        }
      }).catch(() => {})
    }
    
    onMounted(() => {
      loadStudyRooms()
    })
    
    return {
      loading,
      dialogVisible,
      dialogTitle,
      isEdit,
      submitting,
      studyRooms,
      formRef,
      studyRoomForm,
      formRules,
      showAddDialog,
      handleEdit,
      submitForm,
      resetForm,
      handleDelete,
      handleToggleStatus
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
</style>
