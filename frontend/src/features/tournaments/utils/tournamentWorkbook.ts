import type {
  TournamentExportResponse,
  TournamentExportTeamResponse,
} from '@/api/backendAPINinja.schemas'

const benefitLabels: Record<string, string> = {
  none: 'No benefits',
  large_family: 'Large family',
  low_income_family: 'Low-income family',
  single_parent: 'Single mother / single father',
  child_with_disability: 'Family raising a child with a disability',
  fallen_service_member_family: 'Family of a fallen (deceased) service member',
  military_combatant_family: 'Military family (combat veteran)',
  foster_family: "Foster family / family-type children's home",
  other: 'Other',
}

const teamHeaders = [
  'Team ID',
  'Registration ID',
  'Team name',
  'Team email',
  'Organization',
  'Age category',
  'Visibility',
  'Telegram',
  'Discord',
  'Registration date',
  'Registration active',
  'Disqualified',
  'Disqualification reason',
  'Participant count',
] as const

const participantHeaders = [
  'Team ID',
  'Team name',
  'Registration ID',
  'Participant ID',
  'Captain',
  'Full name',
  'Username',
  'Email',
  'Phone',
  'Role',
  'Region / city',
  'School',
  'School grade',
  'Gender',
  'Benefits',
  'Other benefits',
  'Discord',
  'Telegram',
  'Discovery source',
  'Account created',
  'Avatar URL',
] as const

const dateNumberFormat = 'yyyy-mm-dd hh:mm'

function toExcelDate(value: string | null | undefined) {
  if (!value) return ''

  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return ''

  return date.getTime() / 86_400_000 + 25_569
}

function makeTableSheet<T extends object>(
  XLSX: typeof import('xlsx'),
  rows: T[],
  headers: readonly string[],
  dateHeaders: readonly string[] = [],
) {
  const worksheet = XLSX.utils.json_to_sheet(rows, { header: [...headers] })
  const range = worksheet['!ref']
  if (range) worksheet['!autofilter'] = { ref: range }
  worksheet['!cols'] = headers.map((header) => ({
    wch: Math.min(Math.max(header.length + 3, 14), 36),
  }))

  for (const header of dateHeaders) {
    const column = headers.indexOf(header)
    if (column < 0) continue

    for (let row = 1; row <= rows.length; row += 1) {
      const cell = worksheet[XLSX.utils.encode_cell({ r: row, c: column })]
      if (cell && typeof cell.v === 'number') cell.z = dateNumberFormat
    }
  }

  return worksheet
}

function mapTeamRow(team: TournamentExportTeamResponse) {
  return {
    'Team ID': team.team_id,
    'Registration ID': team.registration_id,
    'Team name': team.name,
    'Team email': team.email,
    Organization: team.organization,
    'Age category': team.age_category === 'younger' ? 'Younger (10–13)' : 'Older (14–17)',
    Visibility: team.is_public ? 'Public' : 'Private',
    Telegram: team.contact_telegram,
    Discord: team.contact_discord,
    'Registration date': toExcelDate(team.registered_at),
    'Registration active': team.is_active ? 'Yes' : 'No',
    Disqualified: team.is_disqualified ? 'Yes' : 'No',
    'Disqualification reason': team.disqualification_reason ?? '',
    'Participant count': team.participants.length,
  }
}

function mapParticipantRows(team: TournamentExportTeamResponse) {
  return team.participants.map((participant) => ({
    'Team ID': team.team_id,
    'Team name': team.name,
    'Registration ID': team.registration_id,
    'Participant ID': participant.id,
    Captain: participant.is_captain ? 'Yes' : 'No',
    'Full name': participant.full_name,
    Username: participant.username,
    Email: participant.email,
    Phone: participant.phone,
    Role: participant.role,
    'Region / city': participant.city,
    School: participant.school_name,
    'School grade': participant.school_grade,
    Gender: participant.gender,
    Benefits: participant.benefits.map((benefit) => benefitLabels[benefit] ?? benefit).join(', '),
    'Other benefits': participant.benefits_other,
    Discord: participant.contact_discord,
    Telegram: participant.contact_telegram,
    'Discovery source': participant.discovery_source.join(', '),
    'Account created': toExcelDate(participant.date_joined),
    'Avatar URL': participant.avatar ?? '',
  }))
}

function safeFileName(value: string) {
  return (
    Array.from(value.trim())
      .filter((character) => character.charCodeAt(0) >= 32)
      .join('')
      .replace(/[<>:"/\\|?*]/g, '-')
      .replace(/\s+/g, '-')
      .replace(/-+/g, '-')
      .slice(0, 80) || 'tournament'
  )
}

export async function downloadTournamentWorkbook(data: TournamentExportResponse) {
  const XLSX = await import('xlsx')
  const { tournament, teams } = data
  const workbook = XLSX.utils.book_new()
  const summaryRows = [
    ['Tournament', tournament.name],
    ['Tournament ID', tournament.id],
    ['Status', tournament.status],
    ['Start date', toExcelDate(tournament.start_date)],
    ['End date', toExcelDate(tournament.end_date)],
    ['Finished at', toExcelDate(tournament.finished_at)],
    ['Team limit', tournament.max_teams ?? 'No limit'],
    ['Minimum team members', tournament.min_team_members ?? 'No minimum'],
    ['Registered teams', teams.length],
    ['Participants', teams.reduce((count, team) => count + team.participants.length, 0)],
    ['Description', tournament.description],
  ]
  const summary = XLSX.utils.aoa_to_sheet(summaryRows)
  for (const row of [3, 4, 5]) {
    const cell = summary[XLSX.utils.encode_cell({ r: row, c: 1 })]
    if (cell && typeof cell.v === 'number') cell.z = dateNumberFormat
  }
  summary['!cols'] = [{ wch: 26 }, { wch: 72 }]

  XLSX.utils.book_append_sheet(workbook, summary, 'Tournament')
  XLSX.utils.book_append_sheet(
    workbook,
    makeTableSheet(XLSX, teams.map(mapTeamRow), teamHeaders, ['Registration date']),
    'Teams',
  )
  XLSX.utils.book_append_sheet(
    workbook,
    makeTableSheet(XLSX, teams.flatMap(mapParticipantRows), participantHeaders, [
      'Account created',
    ]),
    'Participants',
  )

  const date = new Date().toISOString().slice(0, 10)
  XLSX.writeFileXLSX(workbook, `${safeFileName(tournament.name)}-export-${date}.xlsx`)
}
