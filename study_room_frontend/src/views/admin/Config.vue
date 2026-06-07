<template>
  <div class="page">
    <el-card shadow="hover">
      <template #header>
        <div class="card-header">
          <span>系统配置</span>
          <el-button type="primary" @click="saveAllConfigs" :loading="saving">保存所有配置</el-button>
        </div>
      </template>

      <el-tabs v-model="activeTab">
        <!-- 预约相关配置 -->
        <el-tab-pane label="预约设置" name="booking">
          <el-form :model="configs" label-width="200px">
            <el-form-item label="信用分预约门槛">
              <el-input-number 
                v-model="configs.credit_score_threshold" 
                :min="0" 
                :max="100"
                :step="1"
              />
              <span class="config-tip">信用分低于此值的学生无法预约</span>
            </el-form-item>
          </el-form>
        </el-tab-pane>

        <!-- 签到相关配置 -->
        <el-tab-pane label="签到设置" name="checkin">
          <el-form :model="configs" label-width="200px">
            <el-form-item label="准时签到（0-10分钟）扣分">
              <el-input-number 
                v-model="configs.no_show_penalty_0_10" 
                :min="0" 
                :max="50"
                :step="1"
              />
              <span class="config-tip">预约开始后0-10分钟内签到扣除的信用分</span>
            </el-form-item>

            <el-form-item label="迟到签到（10-30分钟）扣分">
              <el-input-number 
                v-model="configs.no_show_penalty_10_30" 
                :min="0" 
                :max="50"
                :step="1"
              />
              <span class="config-tip">预约开始后10-30分钟内签到扣除的信用分</span>
            </el-form-item>

            <el-form-item label="严重迟到（30分钟以上）扣分">
              <el-input-number 
                v-model="configs.no_show_penalty_30_plus" 
                :min="0" 
                :max="50"
                :step="1"
              />
              <span class="config-tip">预约开始后30分钟以上未签到扣除的信用分，预约将被取消</span>
            </el-form-item>
          </el-form>
        </el-tab-pane>

        <!-- 临时离开配置 -->
        <el-tab-pane label="临时离开设置" name="tempLeave">
          <el-form :model="configs" label-width="200px">
            <el-form-item label="临时离开时长限制">
              <el-input-number 
                v-model="configs.temp_leave_duration" 
                :min="5" 
                :max="60"
                :step="5"
              />
              <span class="config-tip">单位：分钟。学生临时离开后需在此时间内返回</span>
            </el-form-item>

            <el-form-item label="临时离开次数限制">
              <el-input-number 
                v-model="configs.temp_leave_limit" 
                :min="0" 
                :max="5"
                :step="1"
              />
              <span class="config-tip">单次预约中允许的最大临时离开次数</span>
            </el-form-item>

            <el-form-item label="临时离开超时扣分">
              <el-input-number 
                v-model="configs.temp_leave_penalty" 
                :min="0" 
                :max="50"
                :step="1"
              />
              <span class="config-tip">临时离开超时未返回扣除的信用分</span>
            </el-form-item>
          </el-form>
        </el-tab-pane>

        <!-- 违规处理配置 -->
        <el-tab-pane label="违规处理" name="violation">
          <el-form :model="configs" label-width="200px">
            <el-form-item label="违规次数封禁阈值">
              <el-input-number 
                v-model="configs.violation_threshold" 
                :min="1" 
                :max="10"
                :step="1"
              />
              <span class="config-tip">达到此违规次数后账号将被临时封禁</span>
            </el-form-item>
          </el-form>
        </el-tab-pane>
      </el-tabs>

      <div class="config-summary">
        <el-alert
          title="配置说明"
          type="info"
          :closable="false"
        >
          <ul>
            <li>修改配置后请点击右上角"保存所有配置"按钮</li>
            <li>配置修改后立即生效，影响所有后续操作</li>
            <li>建议定期检查配置是否符合实际管理需求</li>
          </ul>
        </el-alert>
      </div>
    </el-card>
  </div>
</template>

<script>
import request from '@/utils/request'

export default {
  name: 'AdminConfig',
  data() {
    return {
      activeTab: 'booking',
      loading: false,
      saving: false,
      configs: {
        credit_score_threshold: 70,
        no_show_penalty_0_10: 3,
        no_show_penalty_10_30: 5,
        no_show_penalty_30_plus: 15,
        temp_leave_duration: 15,
        temp_leave_limit: 1,
        temp_leave_penalty: 10,
        violation_threshold: 3
      },
      configMap: {} // 存储配置项的ID
    }
  },
  mounted() {
    console.log('Config 组件加载')
    console.log('Token:', localStorage.getItem('token'))
    console.log('User:', localStorage.getItem('user'))
    this.loadConfigs()
  },
  methods: {
    // 加载系统配置
    async loadConfigs() {
      console.log('开始加载系统配置...')
      this.loading = true
      
      try {
        console.log('发送请求:', '/system-config/')  // 注意：不要加 /api 前缀
        const response = await request.get('/system-config/')  // 移除 /api 前缀
        console.log('收到响应:', response)
        
        if (response.code === 200 && response.data) {
          console.log('配置数据:', response.data)
          
          // 将配置数据映射到configs对象
          response.data.forEach(item => {
            if (this.configs.hasOwnProperty(item.key)) {
              this.configs[item.key] = parseInt(item.value)
              this.configMap[item.key] = item.id
            }
          })
          
          console.log('解析后的配置:', this.configs)
          console.log('配置 ID 映射:', this.configMap)
          
          // 如果没有配置数据，提示用户
          if (response.data.length === 0) {
            this.$message.warning('系统配置为空，请联系管理员初始化配置')
          } else {
            this.$message.success(`成功加载 ${response.data.length} 个配置项`)
          }
        } else {
          console.error('响应错误:', response)
          this.$message.error(response.message || '加载配置失败')
        }
      } catch (error) {
        console.error('加载配置异常:', error)
        console.error('Error details:', {
          message: error.message,
          response: error.response,
          request: error.request
        })
        
        // 根据错误类型显示不同的错误提示
        if (error.response) {
          // 服务器响应了错误状态码
          const status = error.response.status
          const data = error.response.data
          
          console.error(`HTTP ${status}:`, data)
          
          if (status === 401) {
            this.$message.error('未授权，请重新登录')
            // 跳转到登录页
            setTimeout(() => {
              this.$router.push('/login')
            }, 1500)
          } else if (status === 403) {
            this.$message.error('没有权限访问系统配置')
          } else if (status === 500) {
            this.$message.error('服务器错误，请稍后再试')
          } else {
            this.$message.error(data.message || '加载配置失败')
          }
        } else if (error.request) {
          // 请求已发出，但没有收到响应
          console.error('没有收到响应')
          this.$message.error('网络连接失败，请检查后端服务是否启动')
        } else {
          // 其他错误
          console.error('请求配置错误')
          this.$message.error('加载配置失败: ' + error.message)
        }
      } finally {
        this.loading = false
      }
    },

    // 保存所有配置
    async saveAllConfigs() {
      this.saving = true
      try {
        const promises = []
        
        // 遍历所有配置项，发送更新请求
        for (const key in this.configs) {
          const id = this.configMap[key]
          if (id) {
            promises.push(
              request.put(`/system-config/${id}/`, {  // 移除 /api 前缀
                key: key,
                value: String(this.configs[key])
              })
            )
          }
        }
        
        await Promise.all(promises)
        this.$message.success('所有配置保存成功')
        this.loadConfigs() // 重新加载配置
      } catch (error) {
        this.$message.error('保存配置失败')
        console.error(error)
      } finally {
        this.saving = false
      }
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

.config-tip {
  margin-left: 10px;
  color: #909399;
  font-size: 12px;
}

.config-summary {
  margin-top: 20px;
}

.config-summary ul {
  margin: 10px 0;
  padding-left: 20px;
}

.config-summary li {
  margin: 5px 0;
  color: #606266;
}

:deep(.el-tabs__content) {
  padding-top: 20px;
}

:deep(.el-form-item) {
  margin-bottom: 30px;
}

:deep(.el-input-number) {
  width: 150px;
}
</style>
