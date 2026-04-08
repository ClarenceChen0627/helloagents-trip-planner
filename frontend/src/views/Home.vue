<template>
  <div class="home-container">
    <div class="bg-decoration">
      <div class="circle circle-1"></div>
      <div class="circle circle-2"></div>
      <div class="circle circle-3"></div>
    </div>

    <div class="page-header">
      <div class="header-actions">
        <a-button size="large" ghost @click="goToHistory">历史计划</a-button>
      </div>
      <div class="icon-wrapper">
        <span class="icon">✈</span>
      </div>
      <h1 class="page-title">智能旅行助手</h1>
      <p class="page-subtitle">基于 AI 的个性化旅行规划，支持保存、回看和持续编辑。</p>
    </div>

    <a-card class="form-card" :bordered="false">
      <a-form :model="formData" layout="vertical" @finish="handleSubmit">
        <div class="form-section">
          <div class="section-header">
            <span class="section-title">目的地与日期</span>
          </div>

          <a-row :gutter="24">
            <a-col :xs="24" :md="8">
              <a-form-item name="city" :rules="[{ required: true, message: '请输入目的地城市' }]">
                <template #label>目的地城市</template>
                <a-input v-model:value="formData.city" placeholder="例如：北京" size="large" />
              </a-form-item>
            </a-col>

            <a-col :xs="24" :md="6">
              <a-form-item name="start_date" :rules="[{ required: true, message: '请选择开始日期' }]">
                <template #label>开始日期</template>
                <a-date-picker v-model:value="formData.start_date" style="width: 100%" size="large" />
              </a-form-item>
            </a-col>

            <a-col :xs="24" :md="6">
              <a-form-item name="end_date" :rules="[{ required: true, message: '请选择结束日期' }]">
                <template #label>结束日期</template>
                <a-date-picker v-model:value="formData.end_date" style="width: 100%" size="large" />
              </a-form-item>
            </a-col>

            <a-col :xs="24" :md="4">
              <a-form-item>
                <template #label>旅行天数</template>
                <div class="days-display">
                  <strong>{{ formData.travel_days }}</strong>
                  <span>天</span>
                </div>
              </a-form-item>
            </a-col>
          </a-row>
        </div>

        <div class="form-section">
          <div class="section-header">
            <span class="section-title">偏好设置</span>
          </div>

          <a-row :gutter="24">
            <a-col :xs="24" :md="8">
              <a-form-item name="transportation">
                <template #label>交通方式</template>
                <a-select v-model:value="formData.transportation" size="large">
                  <a-select-option value="公共交通">公共交通</a-select-option>
                  <a-select-option value="自驾">自驾</a-select-option>
                  <a-select-option value="步行">步行</a-select-option>
                  <a-select-option value="混合">混合</a-select-option>
                </a-select>
              </a-form-item>
            </a-col>

            <a-col :xs="24" :md="8">
              <a-form-item name="accommodation">
                <template #label>住宿偏好</template>
                <a-select v-model:value="formData.accommodation" size="large">
                  <a-select-option value="经济型酒店">经济型酒店</a-select-option>
                  <a-select-option value="舒适型酒店">舒适型酒店</a-select-option>
                  <a-select-option value="豪华酒店">豪华酒店</a-select-option>
                  <a-select-option value="民宿">民宿</a-select-option>
                </a-select>
              </a-form-item>
            </a-col>

            <a-col :xs="24" :md="8">
              <a-form-item name="preferences">
                <template #label>旅行偏好</template>
                <a-checkbox-group v-model:value="formData.preferences" class="preference-group">
                  <a-checkbox value="历史文化">历史文化</a-checkbox>
                  <a-checkbox value="自然风光">自然风光</a-checkbox>
                  <a-checkbox value="美食">美食</a-checkbox>
                  <a-checkbox value="购物">购物</a-checkbox>
                  <a-checkbox value="艺术">艺术</a-checkbox>
                  <a-checkbox value="休闲">休闲</a-checkbox>
                </a-checkbox-group>
              </a-form-item>
            </a-col>
          </a-row>
        </div>

        <div class="form-section">
          <div class="section-header">
            <span class="section-title">额外要求</span>
          </div>

          <a-form-item name="free_text_input">
            <a-textarea
              v-model:value="formData.free_text_input"
              :rows="4"
              placeholder="例如：希望多安排博物馆、带老人出行、避免海鲜等。"
            />
          </a-form-item>
        </div>

        <a-form-item>
          <a-button type="primary" html-type="submit" :loading="loading" size="large" block class="submit-button">
            <template v-if="!loading">开始生成旅行计划</template>
            <template v-else>正在生成中...</template>
          </a-button>
        </a-form-item>

        <a-form-item v-if="loading">
          <div class="loading-container">
            <a-progress
              :percent="loadingProgress"
              status="active"
              :stroke-color="{ '0%': '#1d4ed8', '100%': '#7c3aed' }"
              :stroke-width="10"
            />
            <p class="loading-status">{{ loadingStatus }}</p>
            <p class="loading-timer">已等待 {{ elapsedSeconds }} 秒，多 Agent 流程可能需要 1 到 2 分钟。</p>
          </div>
        </a-form-item>
      </a-form>
    </a-card>
  </div>
</template>

<script setup lang="ts">
import { reactive, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { message } from 'ant-design-vue'
import type { Dayjs } from 'dayjs'
import { generateTripPlan } from '@/services/api'
import type { TripFormData } from '@/types'

type TripFormState = Omit<TripFormData, 'start_date' | 'end_date'> & {
  start_date: Dayjs | null
  end_date: Dayjs | null
}

const router = useRouter()
const loading = ref(false)
const loadingProgress = ref(0)
const loadingStatus = ref('')
const elapsedSeconds = ref(0)

const formData = reactive<TripFormState>({
  city: '',
  start_date: null,
  end_date: null,
  travel_days: 1,
  transportation: '公共交通',
  accommodation: '经济型酒店',
  preferences: [],
  free_text_input: '',
})

const goToHistory = () => {
  router.push('/history')
}

watch([() => formData.start_date, () => formData.end_date], ([start, end]) => {
  if (!start || !end) return

  const days = end.diff(start, 'day') + 1
  if (days > 0 && days <= 30) {
    formData.travel_days = days
    return
  }

  if (days > 30) {
    message.warning('旅行天数不能超过 30 天')
  } else {
    message.warning('结束日期不能早于开始日期')
  }
  formData.end_date = null
})

const handleSubmit = async () => {
  if (!formData.start_date || !formData.end_date) {
    message.error('请选择日期')
    return
  }

  loading.value = true
  loadingProgress.value = 0
  loadingStatus.value = '正在初始化...'
  elapsedSeconds.value = 0

  const timerInterval = setInterval(() => {
    elapsedSeconds.value += 1
  }, 1000)

  const progressStages: [number, string][] = [
    [0, '正在搜索景点...'],
    [25, '正在查询天气...'],
    [50, '正在推荐酒店...'],
    [70, '正在生成行程计划...'],
    [88, '即将完成，请稍候...'],
  ]

  const progressInterval = setInterval(() => {
    if (loadingProgress.value >= 90) return

    loadingProgress.value += 1
    const current = loadingProgress.value
    for (let index = progressStages.length - 1; index >= 0; index -= 1) {
      if (current >= progressStages[index][0]) {
        loadingStatus.value = progressStages[index][1]
        break
      }
    }
  }, 3000)

  try {
    const requestData: TripFormData = {
      city: formData.city,
      start_date: formData.start_date.format('YYYY-MM-DD'),
      end_date: formData.end_date.format('YYYY-MM-DD'),
      travel_days: formData.travel_days,
      transportation: formData.transportation,
      accommodation: formData.accommodation,
      preferences: formData.preferences,
      free_text_input: formData.free_text_input,
    }

    const response = await generateTripPlan(requestData)

    clearInterval(progressInterval)
    clearInterval(timerInterval)
    loadingProgress.value = 100
    loadingStatus.value = '完成'

    if (response.success && response.data && response.plan_id) {
      message.success('旅行计划生成成功')
      setTimeout(() => {
        router.push(`/result/${response.plan_id}`)
      }, 500)
    } else {
      message.error(response.message || '生成失败')
    }
  } catch (error: any) {
    clearInterval(progressInterval)
    clearInterval(timerInterval)
    message.error(error.message || '生成旅行计划失败，请稍后重试')
  } finally {
    setTimeout(() => {
      loading.value = false
      loadingProgress.value = 0
      loadingStatus.value = ''
      elapsedSeconds.value = 0
    }, 1000)
  }
}
</script>

<style scoped>
.home-container {
  min-height: 100vh;
  padding: 60px 20px;
  position: relative;
  overflow: hidden;
  background: linear-gradient(135deg, #0f172a 0%, #1d4ed8 55%, #7c3aed 100%);
}

.bg-decoration {
  position: absolute;
  inset: 0;
  overflow: hidden;
  pointer-events: none;
}

.circle {
  position: absolute;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.08);
  animation: float 20s infinite ease-in-out;
}

.circle-1 {
  width: 340px;
  height: 340px;
  top: -120px;
  left: -80px;
}

.circle-2 {
  width: 220px;
  height: 220px;
  top: 45%;
  right: -60px;
  animation-delay: 6s;
}

.circle-3 {
  width: 180px;
  height: 180px;
  bottom: -60px;
  left: 25%;
  animation-delay: 10s;
}

.page-header {
  position: relative;
  z-index: 1;
  max-width: 1200px;
  margin: 0 auto 40px;
  text-align: center;
}

.header-actions {
  position: absolute;
  top: 0;
  right: 0;
}

.icon-wrapper {
  margin-bottom: 18px;
}

.icon {
  font-size: 72px;
  display: inline-block;
}

.page-title {
  margin: 0 0 14px;
  font-size: 56px;
  color: #fff;
  font-weight: 800;
  letter-spacing: 0.04em;
}

.page-subtitle {
  margin: 0;
  color: rgba(255, 255, 255, 0.9);
  font-size: 20px;
}

.form-card {
  position: relative;
  z-index: 1;
  max-width: 1200px;
  margin: 0 auto;
  border-radius: 24px;
  box-shadow: 0 30px 80px rgba(15, 23, 42, 0.35);
  background: rgba(255, 255, 255, 0.98) !important;
}

.form-section {
  margin-bottom: 28px;
  padding: 24px;
  border: 1px solid #e2e8f0;
  border-radius: 18px;
  background: linear-gradient(135deg, #f8fafc 0%, #ffffff 100%);
}

.section-header {
  margin-bottom: 18px;
  padding-bottom: 10px;
  border-bottom: 2px solid #dbeafe;
}

.section-title {
  font-size: 18px;
  font-weight: 700;
  color: #0f172a;
}

.days-display {
  height: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  border-radius: 12px;
  color: #fff;
  background: linear-gradient(135deg, #1d4ed8 0%, #7c3aed 100%);
}

.days-display strong {
  font-size: 24px;
}

.preference-group {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.submit-button {
  height: 54px;
  border: none;
  border-radius: 999px;
  font-size: 18px;
  font-weight: 700;
  background: linear-gradient(135deg, #1d4ed8 0%, #7c3aed 100%);
}

.loading-container {
  padding: 24px;
  border: 2px dashed #93c5fd;
  border-radius: 18px;
  text-align: center;
  background: #f8fafc;
}

.loading-status {
  margin: 16px 0 8px;
  color: #1d4ed8;
  font-size: 18px;
  font-weight: 600;
}

.loading-timer {
  margin: 0;
  color: #64748b;
}

@keyframes float {
  0%, 100% {
    transform: translateY(0) rotate(0deg);
  }

  50% {
    transform: translateY(-28px) rotate(180deg);
  }
}

@media (max-width: 768px) {
  .home-container {
    padding: 32px 14px;
  }

  .page-title {
    font-size: 40px;
  }

  .page-subtitle {
    font-size: 16px;
  }

  .header-actions {
    position: static;
    margin-bottom: 16px;
  }
}
</style>
