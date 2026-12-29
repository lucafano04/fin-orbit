import { ref, shallowRef } from 'vue'
import { ApiError } from '../../../boot/api'

// only the answer of the latest call counts
export function useRequest<T>() {
  const data = shallowRef<T | null>(null)
  const error = shallowRef<ApiError | null>(null)
  const loading = ref(false)
  let latest = 0

  async function run(request: () => Promise<T>): Promise<void> {
    const mine = ++latest
    data.value = null
    error.value = null
    loading.value = true
    try {
      const answer = await request()
      if (mine === latest) data.value = answer
    } catch (cause) {
      if (mine === latest) error.value = cause instanceof ApiError ? cause : new ApiError(0, 'unknown', 'Something went wrong')
    }
    if (mine === latest) loading.value = false
  }

  return { data, error, loading, run }
}
