import { computed, type Ref } from 'vue'
import { useMutation, useQuery, useQueryClient } from '@tanstack/vue-query'
import type { AdminTeamListItemResponse } from '@/api/backendAPINinja.schemas'
import { customInstance } from '@/lib/apiClient/helpers'

export type ModeratedUser = {
  id: number
  username: string
  email: string
  full_name: string
  role: 'admin' | 'team' | 'jury' | 'organizer'
  is_active: boolean
}

export type AdminUserUpdate = Partial<Pick<ModeratedUser, 'role' | 'is_active'>>

export type PagedAdminUsers = {
  items: ModeratedUser[]
  count: number
}

export type PagedAdminTeams = {
  items: AdminTeamListItemResponse[]
  count: number
}

export const useAdminUsers = (page: Ref<number>, pageSize: Ref<number>, search: Ref<string>) =>
  useQuery({
    queryKey: computed(() => ['admin', 'users', page.value, pageSize.value, search.value.trim()]),
    queryFn: () =>
      customInstance<PagedAdminUsers>({
        url: '/api/accounts/admin/users',
        method: 'GET',
        params: {
          page: page.value,
          page_size: pageSize.value,
          search: search.value.trim() || undefined,
        },
      }),
  })

export const useAdminTeams = (page: Ref<number>, pageSize: Ref<number>, search: Ref<string>) =>
  useQuery({
    queryKey: computed(() => ['admin', 'teams', page.value, pageSize.value, search.value.trim()]),
    queryFn: () =>
      customInstance<PagedAdminTeams>({
        url: '/api/teams/admin',
        method: 'GET',
        params: {
          page: page.value,
          page_size: pageSize.value,
          search: search.value.trim() || undefined,
        },
      }),
  })

export const useUpdateAdminUser = () => {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ id, data }: { id: number; data: AdminUserUpdate }) =>
      customInstance<ModeratedUser>({
        url: `/api/accounts/admin/users/${id}`,
        method: 'PATCH',
        headers: { 'Content-Type': 'application/json' },
        data,
      }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['admin', 'users'] }),
  })
}
