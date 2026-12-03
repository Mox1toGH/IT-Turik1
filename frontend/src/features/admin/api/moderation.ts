import { useMutation, useQuery, useQueryClient } from '@tanstack/vue-query'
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

export const useAdminUsers = () =>
  useQuery({
    queryKey: ['admin', 'users'],
    queryFn: () =>
      customInstance<ModeratedUser[]>({ url: '/api/accounts/admin/users', method: 'GET' }),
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
