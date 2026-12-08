import type { Meta, StoryObj } from '@storybook/vue3-vite'
import { fn } from 'storybook/test'
import { ref } from 'vue'
import UiCheckbox from '@/components/ui/UiCheckbox'

const meta: Meta<typeof UiCheckbox> = {
  title: 'UI/UiCheckbox',
  component: UiCheckbox,
  tags: ['autodocs'],
  argTypes: {
    modelValue: { table: { disable: true } },
    value: { control: 'text' },
    disabled: { control: 'boolean' },
  },
  args: {
    'onUpdate:modelValue': fn(),
    disabled: false,
  },
}

export default meta
type Story = StoryObj<typeof meta>

export const Unchecked: Story = {
  render: (args) => ({
    components: { UiCheckbox },
    setup() {
      const checked = ref(false)
      return { args, checked }
    },
    template: `
      <label style="display: flex; align-items: center; gap: 0.65rem;">
        <ui-checkbox v-bind="args" v-model="checked" />
        <span>Checkbox option</span>
      </label>
    `,
  }),
}

export const Checked: Story = {
  render: (args) => ({
    components: { UiCheckbox },
    setup() {
      const checked = ref(true)
      return { args, checked }
    },
    template: `
      <label style="display: flex; align-items: center; gap: 0.65rem;">
        <ui-checkbox v-bind="args" v-model="checked" />
        <span>Selected option</span>
      </label>
    `,
  }),
}

export const Disabled: Story = {
  args: { disabled: true },
  render: (args) => ({
    components: { UiCheckbox },
    setup() {
      const checked = ref(false)
      return { args, checked }
    },
    template: `
      <label style="display: flex; align-items: center; gap: 0.65rem;">
        <ui-checkbox v-bind="args" v-model="checked" />
        <span>Unavailable option</span>
      </label>
    `,
  }),
}
