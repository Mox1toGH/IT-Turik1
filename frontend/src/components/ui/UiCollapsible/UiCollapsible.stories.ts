import type { Meta, StoryObj } from '@storybook/vue3-vite'
import { ref } from 'vue'
import UiCollapsible from './UiCollapsible.vue'

const meta: Meta<typeof UiCollapsible> = {
  title: 'UI/UiCollapsible',
  component: UiCollapsible,
  tags: ['autodocs'],
  argTypes: {
    open: { control: 'boolean' },
    disabled: { control: 'boolean' },
    triggerLabel: { control: 'text' },
  },
  args: {
    open: false,
    disabled: false,
    triggerLabel: 'Round 1',
  },
}

export default meta
type Story = StoryObj<typeof meta>

export const Default: Story = {
  render: (args) => ({
    components: { UiCollapsible },
    setup() {
      return { args }
    },
    template: `
      <ui-collapsible v-bind="args">
        <template #trigger="{ open }">
          <strong>{{ args.triggerLabel }}</strong>
          <span class="text-muted">{{ open ? 'Hide assignments' : 'Show assignments' }}</span>
        </template>
        <p style="margin: 0;">Assignments and evaluation details go here.</p>
      </ui-collapsible>
    `,
  }),
}

export const Disabled: Story = {
  args: { disabled: true },
}

/** A round can be collapsed independently from each team's jury details. */
export const NestedRoundsAndTeams: Story = {
  render: () => ({
    components: { UiCollapsible },
    setup() {
      const roundOpen = ref(true)
      const phoenixOpen = ref(true)
      const cometOpen = ref(false)
      return { roundOpen, phoenixOpen, cometOpen }
    },
    template: `
      <ui-collapsible v-model:open="roundOpen" style="max-width: 560px;">
        <template #trigger>
          <span>
            <strong>Qualifiers</strong>
            <span class="text-muted" style="display: block;">2 teams · 3/4 evaluations submitted</span>
          </span>
        </template>
        <div style="display: grid; gap: 0.75rem;">
          <ui-collapsible v-model:open="phoenixOpen">
            <template #trigger>
              <span style="display: flex; flex: 1; justify-content: space-between; gap: 1rem;">
                <strong>Team Phoenix</strong>
                <span class="text-muted">2/2 jurors evaluated</span>
              </span>
            </template>
            <p style="margin: 0;">Jury scores and comments for Team Phoenix.</p>
          </ui-collapsible>
          <ui-collapsible v-model:open="cometOpen">
            <template #trigger>
              <span style="display: flex; flex: 1; justify-content: space-between; gap: 1rem;">
                <strong>Team Comet</strong>
                <span class="text-muted">1/2 jurors evaluated</span>
              </span>
            </template>
            <p style="margin: 0;">Jury scores and comments for Team Comet.</p>
          </ui-collapsible>
        </div>
      </ui-collapsible>
    `,
  }),
}
