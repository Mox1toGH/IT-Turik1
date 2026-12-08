import type { Meta, StoryObj } from '@storybook/vue3-vite'
import { ref } from 'vue'
import UiCheckbox from '@/components/ui/UiCheckbox'
import UiCheckboxGroup from '@/components/ui/UiCheckboxGroup'

const meta: Meta<typeof UiCheckboxGroup> = {
  title: 'UI/UiCheckboxGroup',
  component: UiCheckboxGroup,
  tags: ['autodocs'],
  argTypes: {
    modelValue: { table: { disable: true } },
    ariaLabel: { control: 'text' },
    required: { control: 'boolean' },
    disabled: { control: 'boolean' },
  },
  args: {
    ariaLabel: 'Favorite activities',
    required: false,
    disabled: false,
  },
}

export default meta
type Story = StoryObj<typeof meta>

export const Default: Story = {
  render: (args) => ({
    components: { UiCheckbox, UiCheckboxGroup },
    setup() {
      const selected = ref<string[]>(['reading'])
      const options = [
        { value: 'reading', label: 'Reading' },
        { value: 'music', label: 'Music' },
        { value: 'sports', label: 'Sports' },
      ]
      return { args, options, selected }
    },
    template: `
      <div style="display: flex; flex-direction: column; gap: 0.75rem;">
        <ui-checkbox-group v-bind="args" v-model="selected">
          <label
            v-for="option in options"
            :key="option.value"
            style="display: flex; align-items: flex-start; gap: 0.65rem; color: var(--foreground);"
          >
            <ui-checkbox :value="option.value" :aria-label="option.label" />
            <span>{{ option.label }}</span>
          </label>
        </ui-checkbox-group>
        <span style="color: var(--muted-foreground);">Selected: {{ selected.join(', ') || 'none' }}</span>
      </div>
    `,
  }),
}
