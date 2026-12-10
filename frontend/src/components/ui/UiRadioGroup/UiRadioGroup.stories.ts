import type { Meta, StoryObj } from '@storybook/vue3-vite'
import { ref } from 'vue'
import UiRadioGroup from '@/components/ui/UiRadioGroup'

const meta: Meta<typeof UiRadioGroup> = {
  title: 'UI/UiRadioGroup',
  component: UiRadioGroup,
  tags: ['autodocs'],
  argTypes: {
    modelValue: { table: { disable: true } },
    name: { control: 'text' },
    ariaLabel: { control: 'text' },
    required: { control: 'boolean' },
    options: { control: 'object' },
  },
  args: {
    name: 'account-role',
    ariaLabel: 'Account role',
    required: false,
    options: [
      { value: 'player', label: 'Player' },
      { value: 'coach', label: 'Coach' },
    ],
  },
}

export default meta
type Story = StoryObj<typeof meta>

export const Default: Story = {
  render: (args) => ({
    components: { UiRadioGroup },
    setup() {
      const selected = ref('player')
      return { args, selected }
    },
    template: `
      <div style="display: flex; flex-direction: column; gap: 0.75rem;">
        <ui-radio-group v-bind="args" v-model="selected" />
        <span style="color: var(--muted-foreground);">Selected: {{ selected }}</span>
      </div>
    `,
  }),
}
