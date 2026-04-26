<script setup>
import { LoaderCircle } from 'lucide-vue-next'

defineProps({
  size: {
    type: Number,
    default: 16,
  },
})
</script>

<template>
  <LoaderCircle class="spinner" :size="size" />
</template>

<style scoped>
.spinner {
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}
</style>
