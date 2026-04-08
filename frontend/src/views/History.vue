<template>
  <div class="history-container">
    <div class="page-header">
      <a-button size="large" @click="goHome">返回首页</a-button>
      <div class="header-copy">
        <h1>历史计划</h1>
        <p>当前设备上保存的旅行计划会展示在这里。</p>
      </div>
    </div>

    <a-card :bordered="false" class="history-card">
      <a-spin :spinning="loading">
        <template v-if="plans.length > 0">
          <div class="history-list">
            <a-card
              v-for="plan in plans"
              :key="plan.plan_id"
              size="small"
              class="plan-card"
            >
              <template #title>
                <div class="plan-title-row">
                  <span>{{ plan.city }}</span>
                  <span class="plan-dates">{{ plan.start_date }} - {{ plan.end_date }}</span>
                </div>
              </template>

              <p class="plan-summary">{{ plan.overall_suggestions }}</p>

              <div class="plan-meta">
                <span>{{ plan.travel_days }} 天</span>
                <span>更新于 {{ formatDateTime(plan.updated_at) }}</span>
              </div>

              <div class="plan-actions">
                <a-button type="primary" @click="openPlan(plan.plan_id)">查看详情</a-button>
                <a-button danger @click="removePlan(plan.plan_id)">删除</a-button>
              </div>
            </a-card>
          </div>
        </template>

        <a-empty v-else description="当前设备暂无历史计划">
          <a-button type="primary" @click="goHome">去创建旅行计划</a-button>
        </a-empty>
      </a-spin>
    </a-card>
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { message } from 'ant-design-vue'
import { deleteTripPlan, listTripPlans } from '@/services/api'
import type { TripPlanSummary } from '@/types'

const router = useRouter()
const loading = ref(false)
const plans = ref<TripPlanSummary[]>([])

const goHome = () => {
  router.push('/')
}

const openPlan = (planId: string) => {
  router.push(`/result/${planId}`)
}

const formatDateTime = (value: string): string => {
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) {
    return value
  }

  return date.toLocaleString('zh-CN', {
    hour12: false,
  })
}

const loadPlans = async () => {
  loading.value = true

  try {
    const response = await listTripPlans()
    plans.value = response.data || []
  } catch (error: any) {
    message.error(error.message || '加载历史计划失败')
  } finally {
    loading.value = false
  }
}

const removePlan = async (planId: string) => {
  if (!window.confirm('确认删除这条旅行计划吗？')) {
    return
  }

  try {
    await deleteTripPlan(planId)
    plans.value = plans.value.filter((plan) => plan.plan_id !== planId)
    message.success('旅行计划已删除')
  } catch (error: any) {
    message.error(error.message || '删除旅行计划失败')
  }
}

onMounted(() => {
  loadPlans()
})
</script>

<style scoped>
.history-container {
  min-height: 100vh;
  padding: 40px 20px;
  background: linear-gradient(135deg, #f4f7fb 0%, #dce6f2 100%);
}

.page-header {
  max-width: 1100px;
  margin: 0 auto 24px;
  display: flex;
  align-items: center;
  gap: 20px;
}

.header-copy h1 {
  margin: 0 0 8px;
  font-size: 32px;
}

.header-copy p {
  margin: 0;
  color: #666;
}

.history-card {
  max-width: 1100px;
  margin: 0 auto;
  border-radius: 20px;
  box-shadow: 0 20px 40px rgba(37, 63, 97, 0.12);
}

.history-list {
  display: grid;
  gap: 16px;
}

.plan-card {
  border-radius: 14px;
}

.plan-title-row {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  align-items: center;
}

.plan-dates {
  color: #666;
  font-size: 14px;
}

.plan-summary {
  color: #333;
  line-height: 1.7;
  margin-bottom: 12px;
}

.plan-meta {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  color: #666;
  font-size: 14px;
  margin-bottom: 16px;
}

.plan-actions {
  display: flex;
  gap: 12px;
}

@media (max-width: 768px) {
  .page-header {
    flex-direction: column;
    align-items: flex-start;
  }

  .plan-title-row,
  .plan-meta,
  .plan-actions {
    flex-direction: column;
    align-items: flex-start;
  }
}
</style>
