<template>
  <div class="result-container">
    <div class="page-header">
      <a-space wrap>
        <a-button class="back-button" size="large" @click="goBack">返回首页</a-button>
        <a-button size="large" @click="goToHistory">历史计划</a-button>
      </a-space>

      <a-space wrap>
        <a-button v-if="!editMode" @click="toggleEditMode">编辑行程</a-button>
        <a-button v-else type="primary" :loading="savingChanges" @click="saveChanges">保存修改</a-button>
        <a-button v-if="editMode" @click="cancelEdit">取消编辑</a-button>

        <a-dropdown v-if="!editMode && tripPlan">
          <template #overlay>
            <a-menu>
              <a-menu-item key="image" @click="exportAsImage">导出图片</a-menu-item>
              <a-menu-item key="pdf" @click="exportAsPDF">导出 PDF</a-menu-item>
            </a-menu>
          </template>
          <a-button>
            导出行程 <DownOutlined />
          </a-button>
        </a-dropdown>
      </a-space>
    </div>

    <div v-if="loadingPlan" class="loading-state">
      <a-spin size="large" />
    </div>

    <div v-else-if="tripPlan" ref="exportTarget" class="content-wrapper">
      <div class="overview-grid">
        <a-card title="行程概览" :bordered="false" class="overview-card">
          <div class="overview-row">
            <span class="label">城市</span>
            <span class="value">{{ tripPlan.city }}</span>
          </div>
          <div class="overview-row">
            <span class="label">日期</span>
            <span class="value">{{ tripPlan.start_date }} 至 {{ tripPlan.end_date }}</span>
          </div>
          <div class="overview-row">
            <span class="label">建议</span>
            <span class="value">{{ tripPlan.overall_suggestions }}</span>
          </div>
        </a-card>

        <a-card v-if="tripPlan.budget" title="预算明细" :bordered="false" class="budget-card">
          <div class="budget-grid">
            <div class="budget-item">
              <span>景点</span>
              <strong>¥{{ tripPlan.budget.total_attractions }}</strong>
            </div>
            <div class="budget-item">
              <span>住宿</span>
              <strong>¥{{ tripPlan.budget.total_hotels }}</strong>
            </div>
            <div class="budget-item">
              <span>餐饮</span>
              <strong>¥{{ tripPlan.budget.total_meals }}</strong>
            </div>
            <div class="budget-item">
              <span>交通</span>
              <strong>¥{{ tripPlan.budget.total_transportation }}</strong>
            </div>
          </div>
          <div class="budget-total">
            <span>总计</span>
            <strong>¥{{ tripPlan.budget.total }}</strong>
          </div>
        </a-card>
      </div>

      <a-card title="景点地图" :bordered="false" class="map-card">
        <div id="amap-container" class="map-container"></div>
      </a-card>

      <a-card title="每日行程" :bordered="false" class="days-card">
        <a-collapse v-model:activeKey="activeDays">
          <a-collapse-panel
            v-for="(day, dayIndex) in tripPlan.days"
            :key="dayIndex"
            :header="`第 ${day.day_index + 1} 天 · ${day.date}`"
          >
            <div class="day-summary">
              <p><strong>描述：</strong>{{ day.description }}</p>
              <p><strong>交通：</strong>{{ day.transportation }}</p>
              <p><strong>住宿：</strong>{{ day.accommodation }}</p>
            </div>

            <a-divider orientation="left">景点安排</a-divider>

            <div class="attraction-grid">
              <a-card
                v-for="(item, attractionIndex) in day.attractions"
                :key="`${dayIndex}-${attractionIndex}-${item.name}`"
                :title="item.name"
                size="small"
                class="attraction-card"
              >
                <template v-if="editMode" #extra>
                  <a-space>
                    <a-button size="small" @click="moveAttraction(dayIndex, attractionIndex, 'up')" :disabled="attractionIndex === 0">上移</a-button>
                    <a-button size="small" @click="moveAttraction(dayIndex, attractionIndex, 'down')" :disabled="attractionIndex === day.attractions.length - 1">下移</a-button>
                    <a-button size="small" danger @click="deleteAttraction(dayIndex, attractionIndex)">删除</a-button>
                  </a-space>
                </template>

                <img
                  :src="getAttractionImage(item.name, attractionIndex)"
                  :alt="item.name"
                  class="attraction-image"
                  @error="handleImageError"
                />

                <template v-if="editMode">
                  <p class="field-label">地址</p>
                  <a-input v-model:value="item.address" size="small" />

                  <p class="field-label">游览时长（分钟）</p>
                  <a-input-number v-model:value="item.visit_duration" :min="10" :max="480" size="small" class="full-width" />

                  <p class="field-label">描述</p>
                  <a-textarea v-model:value="item.description" :rows="3" />
                </template>

                <template v-else>
                  <p><strong>地址：</strong>{{ item.address }}</p>
                  <p><strong>游览时长：</strong>{{ item.visit_duration }} 分钟</p>
                  <p><strong>描述：</strong>{{ item.description }}</p>
                  <p v-if="item.rating"><strong>评分：</strong>{{ item.rating }}</p>
                  <p v-if="item.ticket_price"><strong>门票：</strong>¥{{ item.ticket_price }}</p>
                </template>
              </a-card>
            </div>

            <a-divider v-if="day.hotel" orientation="left">住宿推荐</a-divider>
            <a-card v-if="day.hotel" size="small" class="hotel-card">
              <p><strong>名称：</strong>{{ day.hotel.name }}</p>
              <p><strong>地址：</strong>{{ day.hotel.address }}</p>
              <p><strong>类型：</strong>{{ day.hotel.type }}</p>
              <p><strong>价格范围：</strong>{{ day.hotel.price_range }}</p>
              <p><strong>评分：</strong>{{ day.hotel.rating }}</p>
            </a-card>

            <a-divider orientation="left">餐饮安排</a-divider>
            <a-list :data-source="day.meals" size="small">
              <template #renderItem="{ item }">
                <a-list-item>
                  <strong>{{ getMealLabel(item.type) }}</strong>
                  <span class="meal-copy">{{ item.name }}</span>
                  <span v-if="item.description" class="meal-copy">- {{ item.description }}</span>
                </a-list-item>
              </template>
            </a-list>
          </a-collapse-panel>
        </a-collapse>
      </a-card>

      <a-card v-if="tripPlan.weather_info?.length" title="天气信息" :bordered="false">
        <div class="weather-grid">
          <a-card v-for="item in tripPlan.weather_info" :key="item.date" size="small" class="weather-card">
            <div class="weather-date">{{ item.date }}</div>
            <div>白天：{{ item.day_weather }} {{ item.day_temp }}°C</div>
            <div>夜间：{{ item.night_weather }} {{ item.night_temp }}°C</div>
            <div>风向：{{ item.wind_direction }} {{ item.wind_power }}</div>
          </a-card>
        </div>
      </a-card>
    </div>

    <a-empty v-else :description="emptyStateDescription">
      <a-button type="primary" @click="goBack">返回首页创建行程</a-button>
    </a-empty>

    <a-back-top :visibility-height="300">
      <div class="back-top-button">↑</div>
    </a-back-top>
  </div>
</template>

<script setup lang="ts">
import { nextTick, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { message } from 'ant-design-vue'
import { DownOutlined } from '@ant-design/icons-vue'
import AMapLoader from '@amap/amap-jsapi-loader'
import html2canvas from 'html2canvas'
import jsPDF from 'jspdf'
import { API_BASE_URL, getTripPlan, updateTripPlan } from '@/services/api'
import type { TripPlan } from '@/types'

const router = useRouter()
const route = useRoute()
const exportTarget = ref<HTMLElement | null>(null)
const tripPlan = ref<TripPlan | null>(null)
const editMode = ref(false)
const savingChanges = ref(false)
const loadingPlan = ref(false)
const emptyStateDescription = ref('暂无旅行计划数据，请先创建行程')
const originalPlan = ref<TripPlan | null>(null)
const attractionPhotos = ref<Record<string, string>>({})
const activeDays = ref<number[]>([0])
const currentPlanId = ref<string | null>(null)
let map: any = null

const goBack = () => {
  router.push('/')
}

const goToHistory = () => {
  router.push('/history')
}

const normalizeEmptyDescription = (error: any): string => {
  const text = error?.message || ''
  if (text.toLowerCase().includes('not found') || text.includes('404')) {
    return '未找到该旅行计划，可能已被删除。'
  }
  return text || '加载旅行计划失败'
}

const loadTripPlan = async (planId: string) => {
  loadingPlan.value = true
  tripPlan.value = null
  attractionPhotos.value = {}

  try {
    const response = await getTripPlan(planId)
    if (!response.success || !response.data) {
      throw new Error(response.message || '未找到旅行计划')
    }

    currentPlanId.value = response.plan_id || planId
    tripPlan.value = response.data
    originalPlan.value = JSON.parse(JSON.stringify(response.data))

    await loadAttractionPhotos()
    await nextTick()
    refreshMap()
  } catch (error: any) {
    emptyStateDescription.value = normalizeEmptyDescription(error)
    message.error(emptyStateDescription.value)
  } finally {
    loadingPlan.value = false
  }
}

onMounted(async () => {
  const planId = typeof route.params.id === 'string' ? route.params.id : ''
  if (!planId) {
    message.warning('请先创建旅行计划，或从历史计划进入结果页')
    router.replace('/')
    return
  }

  await loadTripPlan(planId)
})

const toggleEditMode = () => {
  if (!tripPlan.value) return
  editMode.value = true
  originalPlan.value = JSON.parse(JSON.stringify(tripPlan.value))
  message.info('已进入编辑模式')
}

const saveChanges = async () => {
  if (!tripPlan.value || !currentPlanId.value) return

  savingChanges.value = true

  try {
    const response = await updateTripPlan(currentPlanId.value, tripPlan.value)
    if (!response.success || !response.data) {
      throw new Error(response.message || '保存失败')
    }

    tripPlan.value = response.data
    originalPlan.value = JSON.parse(JSON.stringify(response.data))
    editMode.value = false
    message.success('修改已保存')

    await nextTick()
    refreshMap()
  } catch (error: any) {
    message.error(error.message || '保存修改失败')
  } finally {
    savingChanges.value = false
  }
}

const cancelEdit = () => {
  if (originalPlan.value) {
    tripPlan.value = JSON.parse(JSON.stringify(originalPlan.value))
  }
  editMode.value = false
  message.info('已取消编辑')
}

const deleteAttraction = (dayIndex: number, attractionIndex: number) => {
  if (!tripPlan.value) return

  const day = tripPlan.value.days[dayIndex]
  if (day.attractions.length <= 1) {
    message.warning('每天至少保留一个景点')
    return
  }

  day.attractions.splice(attractionIndex, 1)
  message.success('景点已删除')
}

const moveAttraction = (dayIndex: number, attractionIndex: number, direction: 'up' | 'down') => {
  if (!tripPlan.value) return

  const attractions = tripPlan.value.days[dayIndex].attractions
  if (direction === 'up' && attractionIndex > 0) {
    ;[attractions[attractionIndex - 1], attractions[attractionIndex]] = [
      attractions[attractionIndex],
      attractions[attractionIndex - 1],
    ]
  }

  if (direction === 'down' && attractionIndex < attractions.length - 1) {
    ;[attractions[attractionIndex + 1], attractions[attractionIndex]] = [
      attractions[attractionIndex],
      attractions[attractionIndex + 1],
    ]
  }
}

const getMealLabel = (type: string): string => {
  const labels: Record<string, string> = {
    breakfast: '早餐',
    lunch: '午餐',
    dinner: '晚餐',
    snack: '小吃',
  }
  return labels[type] || type
}

const loadAttractionPhotos = async () => {
  if (!tripPlan.value) return

  const requests = tripPlan.value.days.flatMap((day) =>
    day.attractions.map((attraction) =>
      fetch(`${API_BASE_URL}/api/poi/photo?name=${encodeURIComponent(attraction.name)}`)
        .then((response) => response.json())
        .then((data) => {
          if (data.success && data.data?.photo_url) {
            attractionPhotos.value[attraction.name] = data.data.photo_url
          }
        })
        .catch((error) => {
          console.error(`Failed to load photo for ${attraction.name}:`, error)
        })
    )
  )

  await Promise.all(requests)
}

const getAttractionImage = (name: string, index: number): string => {
  if (attractionPhotos.value[name]) {
    return attractionPhotos.value[name]
  }

  const colors = [
    { start: '#4f46e5', end: '#7c3aed' },
    { start: '#0ea5e9', end: '#14b8a6' },
    { start: '#f97316', end: '#ef4444' },
    { start: '#22c55e', end: '#14b8a6' },
  ]
  const color = colors[index % colors.length]
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="600" height="360">
    <defs>
      <linearGradient id="g${index}" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" stop-color="${color.start}" />
        <stop offset="100%" stop-color="${color.end}" />
      </linearGradient>
    </defs>
    <rect width="600" height="360" rx="24" fill="url(#g${index})" />
    <text x="50%" y="50%" dominant-baseline="middle" text-anchor="middle" fill="#fff" font-size="32" font-family="sans-serif">${name}</text>
  </svg>`
  return `data:image/svg+xml;base64,${btoa(unescape(encodeURIComponent(svg)))}`
}

const handleImageError = (event: Event) => {
  const target = event.target as HTMLImageElement
  target.src =
    'data:image/svg+xml,%3Csvg xmlns="http://www.w3.org/2000/svg" width="600" height="360"%3E%3Crect width="600" height="360" fill="%23dbeafe"/%3E%3Ctext x="50%25" y="50%25" dominant-baseline="middle" text-anchor="middle" fill="%23475569" font-size="28" font-family="sans-serif"%3EImage unavailable%3C/text%3E%3C/svg%3E'
}

const exportAsImage = async () => {
  if (!exportTarget.value || !tripPlan.value) return

  try {
    message.loading({ content: '正在导出图片...', key: 'export', duration: 0 })
    const canvas = await html2canvas(exportTarget.value, {
      backgroundColor: '#f5f7fa',
      scale: 2,
      logging: false,
      useCORS: true,
      allowTaint: true,
    })

    const link = document.createElement('a')
    link.download = `旅行计划_${tripPlan.value.city}_${Date.now()}.png`
    link.href = canvas.toDataURL('image/png')
    link.click()

    message.success({ content: '图片导出成功', key: 'export' })
  } catch (error: any) {
    message.error({ content: `导出图片失败: ${error.message}`, key: 'export' })
  }
}

const exportAsPDF = async () => {
  if (!exportTarget.value || !tripPlan.value) return

  try {
    message.loading({ content: '正在导出 PDF...', key: 'export', duration: 0 })
    const canvas = await html2canvas(exportTarget.value, {
      backgroundColor: '#f5f7fa',
      scale: 2,
      logging: false,
      useCORS: true,
      allowTaint: true,
    })

    const imgData = canvas.toDataURL('image/png')
    const pdf = new jsPDF({ orientation: 'portrait', unit: 'mm', format: 'a4' })
    const pageWidth = 210
    const pageHeight = 297
    const imageHeight = (canvas.height * pageWidth) / canvas.width

    let heightLeft = imageHeight
    let position = 0

    pdf.addImage(imgData, 'PNG', 0, position, pageWidth, imageHeight)
    heightLeft -= pageHeight

    while (heightLeft > 0) {
      position = heightLeft - imageHeight
      pdf.addPage()
      pdf.addImage(imgData, 'PNG', 0, position, pageWidth, imageHeight)
      heightLeft -= pageHeight
    }

    pdf.save(`旅行计划_${tripPlan.value.city}_${Date.now()}.pdf`)
    message.success({ content: 'PDF 导出成功', key: 'export' })
  } catch (error: any) {
    message.error({ content: `导出 PDF 失败: ${error.message}`, key: 'export' })
  }
}

const refreshMap = async () => {
  if (map) {
    map.destroy()
    map = null
  }

  await initMap()
}

const initMap = async () => {
  if (!tripPlan.value) return

  try {
    const AMap = await AMapLoader.load({
      key: import.meta.env.VITE_AMAP_WEB_JS_KEY,
      version: '2.0',
      plugins: ['AMap.Marker', 'AMap.Polyline', 'AMap.InfoWindow'],
    })

    map = new AMap.Map('amap-container', {
      zoom: 12,
      center: [116.397128, 39.916527],
      viewMode: '3D',
    })

    addAttractionMarkers(AMap)
  } catch (error) {
    console.error('Map load failed:', error)
    message.error('地图加载失败')
  }
}

const addAttractionMarkers = (AMap: any) => {
  if (!tripPlan.value || !map) return

  const markers: any[] = []
  const allAttractions: any[] = []

  tripPlan.value.days.forEach((day, dayIndex) => {
    day.attractions.forEach((attraction, attractionIndex) => {
      if (attraction.location?.longitude && attraction.location?.latitude) {
        allAttractions.push({
          ...attraction,
          dayIndex,
          attractionIndex,
        })
      }
    })
  })

  allAttractions.forEach((attraction, index) => {
    const marker = new AMap.Marker({
      position: [attraction.location.longitude, attraction.location.latitude],
      title: attraction.name,
      label: {
        content: `<div style="background:#4f46e5;color:#fff;padding:4px 8px;border-radius:999px;font-size:12px;">${index + 1}</div>`,
        offset: new AMap.Pixel(0, -30),
      },
    })

    const infoWindow = new AMap.InfoWindow({
      content: `
        <div style="padding: 10px; max-width: 260px;">
          <h4 style="margin: 0 0 8px;">${attraction.name}</h4>
          <p style="margin: 4px 0;"><strong>地址：</strong>${attraction.address}</p>
          <p style="margin: 4px 0;"><strong>游览时长：</strong>${attraction.visit_duration} 分钟</p>
          <p style="margin: 4px 0;"><strong>描述：</strong>${attraction.description}</p>
          <p style="margin: 4px 0; color: #2563eb;"><strong>第 ${attraction.dayIndex + 1} 天 · 景点 ${attraction.attractionIndex + 1}</strong></p>
        </div>
      `,
      offset: new AMap.Pixel(0, -30),
    })

    marker.on('click', () => {
      infoWindow.open(map, marker.getPosition())
    })

    markers.push(marker)
  })

  map.add(markers)
  if (markers.length > 0) {
    map.setFitView(markers)
  }

  drawRoutes(AMap, allAttractions)
}

const drawRoutes = (AMap: any, attractions: any[]) => {
  if (!map || attractions.length < 2) return

  const groups: Record<string, any[]> = {}
  attractions.forEach((attraction) => {
    const key = String(attraction.dayIndex)
    groups[key] = groups[key] || []
    groups[key].push(attraction)
  })

  Object.values(groups).forEach((items) => {
    if (items.length < 2) return

    const polyline = new AMap.Polyline({
      path: items.map((item) => [item.location.longitude, item.location.latitude]),
      strokeColor: '#2563eb',
      strokeWeight: 4,
      strokeOpacity: 0.85,
      strokeStyle: 'solid',
      showDir: true,
    })
    map.add(polyline)
  })
}
</script>

<style scoped>
.result-container {
  min-height: 100vh;
  padding: 40px 20px;
  background: linear-gradient(135deg, #f5f7fa 0%, #d8e2ef 100%);
}

.page-header {
  max-width: 1200px;
  margin: 0 auto 24px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
}

.back-button {
  border-radius: 999px;
}

.loading-state {
  min-height: 50vh;
  display: flex;
  align-items: center;
  justify-content: center;
}

.content-wrapper {
  max-width: 1200px;
  margin: 0 auto;
  display: grid;
  gap: 20px;
}

.overview-grid {
  display: grid;
  gap: 20px;
  grid-template-columns: repeat(2, minmax(0, 1fr));
}

.overview-card,
.budget-card,
.map-card,
.days-card {
  border-radius: 18px;
  box-shadow: 0 16px 32px rgba(51, 65, 85, 0.08);
}

.overview-row {
  display: flex;
  flex-direction: column;
  gap: 6px;
  margin-bottom: 14px;
}

.label {
  color: #64748b;
  font-size: 14px;
}

.value {
  color: #0f172a;
  line-height: 1.7;
}

.budget-grid {
  display: grid;
  gap: 12px;
  grid-template-columns: repeat(2, minmax(0, 1fr));
}

.budget-item {
  padding: 14px;
  border-radius: 14px;
  background: linear-gradient(135deg, #eef2ff 0%, #f8fafc 100%);
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.budget-total {
  margin-top: 14px;
  padding: 16px;
  border-radius: 14px;
  background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%);
  color: #fff;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.map-container {
  width: 100%;
  height: 460px;
  border-radius: 14px;
  overflow: hidden;
}

.day-summary p,
.hotel-card p {
  margin-bottom: 8px;
}

.attraction-grid {
  display: grid;
  gap: 16px;
  grid-template-columns: repeat(2, minmax(0, 1fr));
}

.attraction-card,
.weather-card,
.hotel-card {
  border-radius: 14px;
}

.attraction-image {
  width: 100%;
  height: 200px;
  object-fit: cover;
  border-radius: 10px;
  margin-bottom: 12px;
}

.field-label {
  margin: 12px 0 6px;
  color: #64748b;
  font-size: 13px;
}

.full-width {
  width: 100%;
}

.meal-copy {
  margin-left: 8px;
}

.weather-grid {
  display: grid;
  gap: 16px;
  grid-template-columns: repeat(3, minmax(0, 1fr));
}

.weather-date {
  margin-bottom: 10px;
  font-weight: 700;
}

.back-top-button {
  width: 48px;
  height: 48px;
  border-radius: 50%;
  background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%);
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 10px 22px rgba(79, 70, 229, 0.25);
}

@media (max-width: 900px) {
  .page-header,
  .overview-grid,
  .attraction-grid,
  .weather-grid {
    grid-template-columns: 1fr;
  }

  .page-header {
    flex-direction: column;
    align-items: stretch;
  }
}
</style>
